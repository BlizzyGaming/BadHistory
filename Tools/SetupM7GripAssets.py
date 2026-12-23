"""Add weapon sockets, assign physical surface types, and probe AnimGraph editing."""
import unreal as u

a = u.EditorAssetLibrary

def log(msg):
    u.log("M7GA " + str(msg))


def add_socket(mesh, name, loc, rot=(0.0, 0.0, 0.0)):
    existing = mesh.find_socket(name)
    if existing:
        mesh.remove_socket(existing)
    sock = u.StaticMeshSocket(outer=mesh)
    sock.set_editor_property("socket_name", name)
    sock.set_editor_property("relative_location", u.Vector(loc[0], loc[1], loc[2]))
    sock.set_editor_property("relative_rotation", u.Rotator(rot[0], rot[1], rot[2]))
    mesh.add_socket(sock)
    found = mesh.find_socket(name)
    log(mesh.get_name() + " " + name + " loc=" + str(found.relative_location if found else None))


# Socket layout from mesh bounds. Barrel is +X on these imports.
# Grip is the attach origin correction; LeftGrip is the support-hand target; Muzzle is the barrel tip.
weapons = {
    "/Game/Combat/Weapons/Meshes/SM_M1911": {
        "Grip": ((0.4, -1.6, 3.2), (0.0, 0.0, 0.0)),
        "LeftGrip": ((2.2, -1.4, 6.4), (0.0, 0.0, 0.0)),
        "Muzzle": ((16.4, -3.6, 12.2), (0.0, 0.0, 0.0)),
    },
    "/Game/Combat/Weapons/Meshes/SM_Revolver": {
        "Grip": ((0.2, 0.0, 3.4), (0.0, 0.0, 0.0)),
        "LeftGrip": ((3.6, 0.0, 7.2), (0.0, 0.0, 0.0)),
        "Muzzle": ((30.2, 0.0, 13.4), (0.0, 0.0, 0.0)),
    },
    "/Game/Combat/Weapons/Meshes/SM_Shotgun": {
        "Grip": ((-38.0, 0.0, -1.2), (0.0, 0.0, 0.0)),
        "LeftGrip": ((14.0, 0.0, 1.4), (0.0, 0.0, 0.0)),
        "Muzzle": ((60.8, 0.0, 2.2), (0.0, 0.0, 0.0)),
    },
    "/Game/Combat/Weapons/Meshes/SM_Rifle": {
        "Grip": ((-18.0, 0.4, -2.4), (0.0, 0.0, 0.0)),
        "LeftGrip": ((16.0, 0.4, 1.0), (0.0, 0.0, 0.0)),
        "Muzzle": ((61.2, 0.6, 3.4), (0.0, 0.0, 0.0)),
    },
}

for path, socks in weapons.items():
    mesh = a.load_asset(path)
    if not mesh:
        raise RuntimeError("missing " + path)
    for name, (loc, rot) in socks.items():
        add_socket(mesh, name, loc, rot)
    a.save_loaded_asset(mesh, False)
    log("saved " + path)

# Physical surface types. Enum may still only expose DEFAULT until editor reload.
surface_map = {
    "/Game/Combat/Physics/PM_Concrete": 1,
    "/Game/Combat/Physics/PM_Asphalt": 2,
    "/Game/Combat/Physics/PM_Wood": 3,
    "/Game/Combat/Physics/PM_Metal": 4,
    "/Game/Combat/Physics/PM_Glass": 5,
    "/Game/Combat/Physics/PM_Dirt": 6,
    "/Game/Combat/Physics/PM_Flesh": 7,
}
for path, value in surface_map.items():
    pm = a.load_asset(path)
    if not pm:
        log("missing " + path)
        continue
    try:
        pm.set_editor_property("surface_type", value)
        log(path.split("/")[-1] + " set int " + str(pm.get_editor_property("surface_type")))
    except Exception as exc:
        log(path.split("/")[-1] + " int fail " + repr(exc))
        try:
            enum_name = "SURFACE_TYPE" + str(value)
            enum_val = getattr(u.PhysicalSurface, enum_name)
            pm.set_editor_property("surface_type", enum_val)
            log(path.split("/")[-1] + " set enum " + str(pm.get_editor_property("surface_type")))
        except Exception as exc2:
            log(path.split("/")[-1] + " enum fail " + repr(exc2))
    a.save_loaded_asset(pm, False)

# AnimGraph editing probe
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
graphs = abp.get_animation_graphs()
anim = None
for g in graphs:
    if g.get_name() == "AnimGraph":
        anim = g
        break
log("animgraph=" + str(anim))
if anim:
    log("anim methods=" + ",".join([n for n in dir(anim) if not n.startswith("_")][:80]))
    try:
        log("schema=" + str(anim.get_schema()))
    except Exception as exc:
        log("schema fail " + repr(exc))

for lib_name in ["AnimationBlueprintLibrary", "AnimGraphLibrary", "BlueprintEditorLibrary", "KismetEditorUtilities"]:
    log(lib_name + "=" + str(hasattr(u, lib_name)))
    if hasattr(u, lib_name):
        lib = getattr(u, lib_name)
        names = [n for n in dir(lib) if "node" in n.lower() or "graph" in n.lower() or "ik" in n.lower()]
        log(lib_name + " methods=" + ",".join(names[:40]))

# DSL read of AnimGraph
try:
    c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
    d = u.get_default_object(c)
    dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "AnimGraph", False))
    text = dsl.get_editor_property("dsl") if dsl else ""
    log("anim dsl len=" + str(len(text or "")))
    if text:
        from pathlib import Path
        Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + "/ABP_Unarmed_AnimGraph.txt").write_text(text, encoding="utf8")
except Exception as exc:
    log("anim dsl fail " + repr(exc))

log("done")
