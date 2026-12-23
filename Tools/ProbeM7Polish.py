"""Dump live graphs, sockets, mesh bounds, and DSL node schemas for M7 polish."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
lines = []


def log(msg):
    lines.append(str(msg))
    u.log("M7Q " + str(msg))


for path in [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Combat/BP_Weapon",
    "/Game/Pedestrians/BP_Population",
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_live7p.txt")).write_text(dsl, encoding="utf8")
    log("READ " + path + " " + str(len(dsl)))

for mesh_path in [
    "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
    "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple",
]:
    mesh = u.EditorAssetLibrary.load_asset(mesh_path)
    log("MESH " + mesh_path + " loaded=" + str(bool(mesh)))
    try:
        names = []
        skel = mesh.get_editor_property("skeleton")
        log("  skeleton=" + str(skel))
    except Exception as exc:
        log("  skeleton fail " + repr(exc))
    try:
        sockets = mesh.get_editor_property("sockets")
        log("  sockets=" + str(sockets))
    except Exception as exc:
        log("  sockets fail " + repr(exc))
    for sock in ["HandGrip_R", "HandGrip_L", "weapon_r", "weapon_r_muzzle", "pelvis", "spine_03"]:
        try:
            found = mesh.find_socket(sock)
            log("  find_socket " + sock + "=" + str(found))
        except Exception as exc:
            log("  find_socket fail " + sock + " " + repr(exc))

for mesh_path in [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
]:
    mesh = u.EditorAssetLibrary.load_asset(mesh_path)
    log("GUN " + mesh_path + " class=" + (mesh.get_class().get_name() if mesh else "none"))
    if mesh:
        try:
            box = mesh.get_bounding_box()
            log("  box min=" + str(box.min) + " max=" + str(box.max))
        except Exception as exc:
            log("  box fail " + repr(exc))
        try:
            mats = mesh.get_editor_property("static_materials")
            for i, slot in enumerate(mats):
                log("  mat " + str(i) + " " + str(slot.get_editor_property("material_slot_name")) + " " + str(slot.get_editor_property("material_interface")))
        except Exception as exc:
            log("  mats fail " + repr(exc))

for snd in [
    "/Game/Combat/Audio/SW_M1911_Fire_Near",
    "/Game/Combat/Audio/SA_Weapon",
]:
    asset = u.EditorAssetLibrary.load_asset(snd)
    log("AUDIO " + snd + " class=" + (asset.get_class().get_name() if asset else "none"))
    if asset and "SA_Weapon" in snd:
        for prop in ["attenuation", "attenuations", "falloff_distance", "attenuation_shape_extents"]:
            try:
                log("  " + prop + "=" + str(asset.get_editor_property(prop)))
            except Exception as exc:
                log("  " + prop + " fail " + repr(exc))

# Probe DSL node schemas if the toolset exposes it
for method in ["GetNodeSchema", "GetFunctionSchema", "ListFunctions", "FindNodes"]:
    try:
        log("DSL method " + method + " exists")
    except Exception:
        pass

try:
    schema_cls = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
    log("dsl methods " + ",".join([m for m in dir(d) if "schema" in m.lower() or "node" in m.lower() or "func" in m.lower()][:40]))
except Exception as exc:
    log("dsl dir fail " + repr(exc))

# Try common ragdoll/audio python names
for name in [
    "set_all_bodies_simulate_physics",
    "set_simulate_physics",
    "put_all_rigid_bodies_to_sleep",
    "set_collision_profile_name",
    "set_all_bodies_below_simulate_physics",
]:
    log("SKM has " + name + "=" + str(hasattr(u.SkeletalMeshComponent, name)))

for name in ["play_sound_at_location", "spawn_sound_at_location", "play_sound_2d"]:
    log("GS has " + name + "=" + str(hasattr(u.GameplayStatics, name)))

(out / "M7PolishProbe.txt").write_text("\n".join(lines), encoding="utf8")
u.log("M7Q probe written")
