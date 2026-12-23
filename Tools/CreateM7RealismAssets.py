"""Create combat FX materials, physical materials, impact audio, sockets, and BP_CombatShot."""
import math
import random
import struct
import wave
from pathlib import Path

import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
ed = u.MaterialEditingLibrary
WAV_DIR = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\sfx_ready")
WAV_DIR.mkdir(parents=True, exist_ok=True)


def log(msg):
    u.log("M7A " + str(msg))


def ensure_folder(path):
    if not a.does_directory_exist(path):
        a.make_directory(path)


def save(asset):
    if asset:
        a.save_loaded_asset(asset, False)


def make_unlit(name, folder, color, emissive, opacity, translucent):
    ensure_folder(folder)
    path = folder + "/" + name
    mat = a.load_asset(path) if a.does_asset_exist(path) else tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    try:
        ed.delete_all_material_expressions(mat)
    except Exception:
        pass
    try:
        mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    except Exception as exc:
        log("unlit fail " + name + " " + str(exc))
    if translucent:
        try:
            mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
        except Exception as exc:
            log("trans fail " + name + " " + str(exc))
    col = ed.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -320, 0)
    col.set_editor_property("constant", u.LinearColor(color[0], color[1], color[2], 1.0))
    ed.connect_material_property(col, "", u.MaterialProperty.MP_BASE_COLOR)
    em = ed.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -320, 160)
    em.set_editor_property("constant", u.LinearColor(emissive[0], emissive[1], emissive[2], 1.0))
    ed.connect_material_property(em, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    if translucent:
        op = ed.create_material_expression(mat, u.MaterialExpressionConstant, -320, 300)
        op.set_editor_property("r", opacity)
        ed.connect_material_property(op, "", u.MaterialProperty.MP_OPACITY)
    ed.recompile_material(mat)
    save(mat)
    log("unlit " + name)
    return mat


def make_decal(name, folder, color, opacity):
    ensure_folder(folder)
    path = folder + "/" + name
    mat = a.load_asset(path) if a.does_asset_exist(path) else tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
    try:
        ed.delete_all_material_expressions(mat)
    except Exception:
        pass
    try:
        mat.set_editor_property("material_domain", u.MaterialDomain.MD_DEFERRED_DECAL)
    except Exception as exc:
        log("decal domain fail " + name + " " + str(exc))
    try:
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT_COLORED_TRANSMITTANCE)
    except Exception as exc:
        log("decal blend fail " + name + " " + str(exc))
    col = ed.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -320, 0)
    col.set_editor_property("constant", u.LinearColor(color[0], color[1], color[2], 1.0))
    ed.connect_material_property(col, "", u.MaterialProperty.MP_BASE_COLOR)
    op = ed.create_material_expression(mat, u.MaterialExpressionConstant, -320, 160)
    op.set_editor_property("r", opacity)
    try:
        ed.connect_material_property(op, "", u.MaterialProperty.MP_OPACITY)
    except Exception as exc:
        log("decal opacity fail " + name + " " + str(exc))
    rough = ed.create_material_expression(mat, u.MaterialExpressionConstant, -320, 260)
    rough.set_editor_property("r", 0.82)
    try:
        ed.connect_material_property(rough, "", u.MaterialProperty.MP_ROUGHNESS)
    except Exception:
        pass
    ed.recompile_material(mat)
    save(mat)
    log("decal " + name)
    return mat


def make_phys(name, surface):
    folder = "/Game/Combat/Physics"
    ensure_folder(folder)
    path = folder + "/" + name
    if a.does_asset_exist(path):
        pm = a.load_asset(path)
    else:
        factory = u.PhysicalMaterialFactoryNew()
        pm = tools.create_asset(name, folder, u.PhysicalMaterial, factory)
    try:
        pm.set_editor_property("surface_type", surface)
    except Exception as exc:
        log("phys surface fail " + name + " " + str(exc))
    save(pm)
    log("phys " + name + " " + str(surface))
    return pm


def assign_phys(mat_path, pm):
    mat = a.load_asset(mat_path)
    if not mat or not pm:
        log("phys assign missing " + mat_path)
        return
    try:
        mat.set_editor_property("phys_material", pm)
        save(mat)
        log("physmat " + mat_path)
    except Exception as exc:
        log("physmat fail " + mat_path + " " + str(exc))


def write_wav(path, samples, rate=48000):
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        frames = b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767)))) for s in samples)
        wf.writeframes(frames)


def impact_samples(kind, seconds=0.28, rate=48000):
    n = int(seconds * rate)
    rng = random.Random(hash(kind) & 0xFFFF)
    out = []
    for i in range(n):
        t = i / rate
        env = math.exp(-t * (18.0 if kind != "glass" else 9.0))
        noise = rng.uniform(-1.0, 1.0)
        if kind == "concrete":
            tone = math.sin(2 * math.pi * 180 * t) * 0.25
            s = (noise * 0.55 + tone) * env * 0.55
        elif kind == "asphalt":
            tone = math.sin(2 * math.pi * 140 * t) * 0.2
            s = (noise * 0.6 + tone) * env * 0.5
        elif kind == "wood":
            tone = math.sin(2 * math.pi * 320 * t) * math.exp(-t * 22)
            s = (noise * 0.28 + tone * 0.7) * env * 0.6
        elif kind == "metal":
            tone = math.sin(2 * math.pi * 880 * t) * math.exp(-t * 8) + math.sin(2 * math.pi * 1320 * t) * math.exp(-t * 11)
            s = (noise * 0.12 + tone * 0.55) * env * 0.5
        elif kind == "glass":
            tone = math.sin(2 * math.pi * 2100 * t) * math.exp(-t * 7) + math.sin(2 * math.pi * 3400 * t) * math.exp(-t * 10)
            s = (noise * 0.18 + tone * 0.5) * env * 0.45
        elif kind == "dirt":
            s = noise * env * 0.42
        else:
            tone = math.sin(2 * math.pi * 90 * t) * 0.35
            s = (noise * 0.22 + tone) * math.exp(-t * 14) * 0.5
        out.append(s)
    return out


def import_wav(src):
    task = u.AssetImportTask()
    task.filename = str(src)
    task.destination_path = "/Game/Combat/Audio"
    task.destination_name = src.stem
    task.replace_existing = True
    task.automated = True
    task.save = True
    tools.import_asset_tasks([task])
    snd = a.load_asset("/Game/Combat/Audio/" + src.stem)
    log("wav " + src.stem + " ok=" + str(bool(snd)))
    return snd


def add_socket(mesh, name, loc):
    if not mesh:
        return
    existing = None
    try:
        existing = mesh.find_socket(name)
    except Exception:
        existing = None
    if existing:
        try:
            existing.set_editor_property("relative_location", u.Vector(loc[0], loc[1], loc[2]))
        except Exception:
            pass
        save(mesh)
        log("socket update " + mesh.get_name() + " " + name)
        return
    try:
        sock = u.StaticMeshSocket()
        sock.set_editor_property("socket_name", name)
        sock.set_editor_property("relative_location", u.Vector(loc[0], loc[1], loc[2]))
        mesh.add_socket(sock)
        save(mesh)
        log("socket add " + mesh.get_name() + " " + name)
    except Exception as exc:
        log("socket fail " + mesh.get_name() + " " + name + " " + repr(exc))


def add_var(path, name, kind):
    bp = a.load_asset(path)
    existing = [str(x).split(".")[-1] for x in b.list_member_variable_names(bp)]
    if name in existing:
        return
    if kind in ("float", "int", "bool", "string"):
        typed = b.get_basic_type_by_name(kind)
    elif kind == "vector":
        typed = b.get_struct_type(u.Vector.static_struct())
    elif kind == "rotator":
        typed = b.get_struct_type(u.Rotator.static_struct())
    elif kind == "actor":
        typed = b.get_object_reference_type(u.Actor.static_class())
    elif kind == "static":
        typed = b.get_object_reference_type(u.StaticMeshComponent.static_class())
    else:
        typed = b.get_basic_type_by_name("float")
    b.add_member_variable(bp, name, typed)
    try:
        b.set_blueprint_variable_instance_editable(bp, name, True)
    except Exception:
        pass
    log("var " + path.split("/")[-1] + " " + name)


# Materials
fx = "/Game/Combat/FX"
make_unlit("M_MuzzleFlash", fx, (1.0, 0.62, 0.22), (8.0, 3.4, 0.6), 0.72, True)
make_unlit("M_Tracer", fx, (0.72, 0.62, 0.38), (0.55, 0.42, 0.18), 0.35, True)
make_unlit("M_BloodMist", fx, (0.18, 0.02, 0.02), (0.04, 0.0, 0.0), 0.7, True)
make_unlit("M_ImpactDust", fx, (0.42, 0.38, 0.32), (0.02, 0.02, 0.015), 0.45, True)
make_unlit("M_ImpactSpark", fx, (0.85, 0.72, 0.4), (2.2, 1.4, 0.4), 0.8, True)
make_decal("M_DecalBlood", fx, (0.16, 0.015, 0.012), 0.78)
make_decal("M_DecalConcrete", fx, (0.18, 0.17, 0.15), 0.55)
make_decal("M_DecalAsphalt", fx, (0.08, 0.08, 0.08), 0.6)
make_decal("M_DecalWood", fx, (0.22, 0.14, 0.07), 0.58)
make_decal("M_DecalMetal", fx, (0.28, 0.28, 0.26), 0.5)
make_decal("M_DecalGlass", fx, (0.55, 0.62, 0.64), 0.42)
make_decal("M_DecalDirt", fx, (0.28, 0.22, 0.12), 0.58)

# Physical materials
def surface_value(index):
    name = "SURFACE_TYPE" + str(index)
    if hasattr(u.PhysicalSurface, name):
        return getattr(u.PhysicalSurface, name)
    try:
        return u.PhysicalSurface.cast(index)
    except Exception:
        return index


surfaces = {
    "PM_Concrete": surface_value(1),
    "PM_Asphalt": surface_value(2),
    "PM_Wood": surface_value(3),
    "PM_Metal": surface_value(4),
    "PM_Glass": surface_value(5),
    "PM_Dirt": surface_value(6),
    "PM_Flesh": surface_value(7),
}
pms = {name: make_phys(name, surf) for name, surf in surfaces.items()}
assign_phys("/Game/LasVegas/Materials/M_LV_Walk", pms["PM_Concrete"])
assign_phys("/Game/LasVegas/Materials/M_LV_White", pms["PM_Concrete"])
assign_phys("/Game/LasVegas/Materials/M_LV_Cream", pms["PM_Concrete"])
assign_phys("/Game/LasVegas/Materials/M_LV_Sage", pms["PM_Concrete"])
assign_phys("/Game/LasVegas/Materials/M_LV_Road", pms["PM_Asphalt"])
assign_phys("/Game/LasVegas/Materials/M_LV_Clay", pms["PM_Wood"])
assign_phys("/Game/LasVegas/Materials/M_LV_Plum", pms["PM_Wood"])
assign_phys("/Game/LasVegas/Materials/M_LV_Metal", pms["PM_Metal"])
assign_phys("/Game/LasVegas/Materials/M_LV_Turquoise", pms["PM_Metal"])
assign_phys("/Game/LasVegas/Materials/M_LV_Glass", pms["PM_Glass"])
assign_phys("/Game/LasVegas/Materials/M_LV_Sand", pms["PM_Dirt"])
assign_phys("/Game/LasVegas/Materials/M_LV_Mesa", pms["PM_Dirt"])
assign_phys("/Game/Combat/Weapons/Materials/M_ShotgunWood", pms["PM_Wood"])
assign_phys("/Game/Combat/Weapons/Materials/M_ShotgunMetal", pms["PM_Metal"])

# Impact audio generated in-project from noise; no paid library.
for kind, stem in [
    ("concrete", "SW_Impact_Concrete"),
    ("asphalt", "SW_Impact_Asphalt"),
    ("wood", "SW_Impact_Wood"),
    ("metal", "SW_Impact_Metal"),
    ("glass", "SW_Impact_Glass"),
    ("dirt", "SW_Impact_Dirt"),
    ("flesh", "SW_Impact_Flesh"),
]:
    wav = WAV_DIR / (stem + ".wav")
    write_wav(wav, impact_samples(kind))
    import_wav(wav)

# Weapon sockets for left-hand targets
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_M1911"), "LeftGrip", (1.5, 0.0, 4.2))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_Revolver"), "LeftGrip", (3.2, 0.0, 5.0))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun"), "LeftGrip", (24.0, 0.0, 1.6))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_Rifle"), "LeftGrip", (20.0, 0.0, 1.2))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_M1911"), "Grip", (-1.0, 0.0, 3.0))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_Revolver"), "Grip", (0.0, 0.0, 4.0))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun"), "Grip", (-18.0, 0.0, 1.0))
add_socket(a.load_asset("/Game/Combat/Weapons/Meshes/SM_Rifle"), "Grip", (-8.0, 0.0, 0.5))

# BP_CombatShot
ensure_folder("/Game/Combat")
shot_path = "/Game/Combat/BP_CombatShot"
if not a.does_asset_exist(shot_path):
    factory = u.BlueprintFactory()
    factory.set_editor_property("parent_class", u.Actor)
    bp = tools.create_asset("BP_CombatShot", "/Game/Combat", u.Blueprint, factory)
    save(bp)
    log("created BP_CombatShot")
for name, kind in [
    ("LifeLeft", "float"),
    ("ShotDamage", "float"),
    ("ShotRange", "float"),
    ("PelletScale", "float"),
    ("ImpactPoint", "vector"),
    ("TraceEnd", "vector"),
    ("FlashMesh", "static"),
    ("TracerMesh", "static"),
    ("bResolved", "bool"),
    ("SurfaceKind", "int"),
]:
    add_var(shot_path, name, kind)
b.compile_blueprint(a.load_asset(shot_path))
save(a.load_asset(shot_path))

# Extra handling / blood vars
for path, vars_ in [
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", [
        ("GripX", "float"), ("GripY", "float"), ("GripZ", "float"),
        ("GripPitch", "float"), ("GripYaw", "float"), ("GripRoll", "float"),
        ("LeftGripX", "float"), ("LeftGripY", "float"), ("LeftGripZ", "float"),
        ("HandlingProfile", "int"), ("PelletCount", "int"), ("CombatHoldUntil", "float"),
        ("LeftHandIK", "float"),
    ]),
    ("/Game/Combat/BP_CombatDirector", [("BloodLevel", "int"), ("DebugDamage", "bool")]),
    ("/Game/Combat/BP_Weapon", [
        ("GripX", "float"), ("GripY", "float"), ("GripZ", "float"),
        ("LeftGripX", "float"), ("LeftGripY", "float"), ("LeftGripZ", "float"),
        ("HandlingProfile", "int"), ("PelletCount", "int"),
    ]),
    ("/Game/Combat/BP_HostileNPC", [("HandlingProfile", "int")]),
    ("/Game/Pedestrians/BP_Pedestrian", [("WoundCount", "int")]),
    ("/Game/Combat/BP_CombatFX", [("FxMode", "int"), ("BloodLevel", "int")]),
]:
    for name, kind in vars_:
        add_var(path, name, kind)
    b.compile_blueprint(a.load_asset(path))
    save(a.load_asset(path))

# Weapon handling defaults on child CDOs
handling = {
    "/Game/Combat/BP_Weapon_M1911": dict(grip_x=1.4, grip_y=1.1, grip_z=-0.6, grip_pitch=0.0, grip_yaw=0.0, grip_roll=0.0, left_grip_x=1.5, left_grip_y=0.0, left_grip_z=4.2, handling_profile=1, pellet_count=1),
    "/Game/Combat/BP_Weapon_Revolver": dict(grip_x=0.6, grip_y=1.0, grip_z=-0.4, grip_pitch=0.0, grip_yaw=0.0, grip_roll=0.0, left_grip_x=3.2, left_grip_y=0.0, left_grip_z=5.0, handling_profile=2, pellet_count=1),
    "/Game/Combat/BP_Weapon_Shotgun": dict(grip_x=16.0, grip_y=1.6, grip_z=-1.8, grip_pitch=0.0, grip_yaw=0.0, grip_roll=0.0, left_grip_x=24.0, left_grip_y=0.0, left_grip_z=1.6, handling_profile=3, pellet_count=8),
    "/Game/Combat/BP_Weapon_Rifle": dict(grip_x=8.0, grip_y=1.4, grip_z=-1.4, grip_pitch=0.0, grip_yaw=0.0, grip_roll=0.0, left_grip_x=20.0, left_grip_y=0.0, left_grip_z=1.2, handling_profile=3, pellet_count=1),
}
for path, values in handling.items():
    bp = a.load_asset(path)
    cdo = u.get_default_object(bp.generated_class())
    for key, value in values.items():
        try:
            cdo.set_editor_property(key, value)
        except Exception as exc:
            log("cdo fail " + path + " " + key + " " + str(exc))
    b.compile_blueprint(bp)
    save(bp)
    log("handling " + path)

director = a.load_asset("/Game/Combat/BP_CombatDirector")
try:
    u.get_default_object(director.generated_class()).set_editor_property("blood_level", 2)
    u.get_default_object(director.generated_class()).set_editor_property("debug_damage", False)
except Exception as exc:
    log("director defaults fail " + str(exc))
save(director)

log("assets done")
