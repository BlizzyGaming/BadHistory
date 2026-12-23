"""Finish weapon mesh, material, attenuation, and audio import."""
import unreal as u
from pathlib import Path

ROOT = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads")
AUDIO = ROOT / "sfx_ready"
a = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()


def log(msg):
    u.log("M7F " + str(msg))


def import_static(src, dest_name):
    task = u.AssetImportTask()
    task.filename = str(src)
    task.destination_path = "/Game/Combat/Weapons/Meshes"
    task.destination_name = dest_name
    task.replace_existing = True
    task.automated = True
    task.save = True
    try:
        options = u.FbxImportUI()
        options.set_editor_property("import_mesh", True)
        options.set_editor_property("import_as_skeletal", False)
        options.set_editor_property("import_animations", False)
        options.set_editor_property("import_materials", False)
        options.set_editor_property("import_textures", False)
        data = options.get_editor_property("static_mesh_import_data")
        data.set_editor_property("combine_meshes", True)
        data.set_editor_property("auto_generate_collision", False)
        task.options = options
    except Exception as exc:
        log("fbx options fail " + str(exc))
    tools.import_asset_tasks([task])
    mesh = a.load_asset("/Game/Combat/Weapons/Meshes/" + dest_name)
    log("mesh " + dest_name + " ok=" + str(bool(mesh)) + " class=" + (mesh.get_class().get_name() if mesh else "none"))
    return mesh


def assign(mesh, mat_path, slot=0):
    mat = a.load_asset(mat_path)
    if not mesh or not mat:
        log("assign missing " + mat_path)
        return
    try:
        mesh.set_material(slot, mat)
    except Exception as exc:
        log("set_material fail " + str(exc))
    a.save_loaded_asset(mesh, False)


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


sm_pistol = import_static(ROOT / "combined/SM_M1911.fbx", "SM_M1911")
sm_rev = import_static(ROOT / "combined/SM_Revolver.fbx", "SM_Revolver")
sm_rifle = import_static(ROOT / "combined/SM_Rifle.fbx", "SM_Rifle")
sm_shot = a.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun")
assign(sm_pistol, "/Game/Combat/Weapons/Materials/M_M1911")
assign(sm_rev, "/Game/Combat/Weapons/Materials/M_Revolver")
assign(sm_rifle, "/Game/Combat/Weapons/Materials/M_Rifle")
if sm_shot:
    assign(sm_shot, "/Game/Combat/Weapons/Materials/M_ShotgunMetal", 0)
    assign(sm_shot, "/Game/Combat/Weapons/Materials/M_ShotgunWood", 1)

for mesh, name in [
    (sm_pistol, "SM_M1911"),
    (sm_rev, "SM_Revolver"),
    (sm_rifle, "SM_Rifle"),
    (sm_shot, "SM_Shotgun"),
]:
    if not mesh:
        continue
    try:
        bounds = mesh.get_bounds()
        log(name + " origin=" + str(bounds.origin) + " extent=" + str(bounds.box_extent))
    except Exception as exc:
        log(name + " bounds fail " + str(exc))

# Attenuation
folder = "/Game/Combat/Audio"
if not a.does_directory_exist(folder):
    a.make_directory(folder)
path = folder + "/SA_Weapon"
if a.does_asset_exist(path):
    att = a.load_asset(path)
else:
    factory = u.SoundAttenuationFactory()
    att = tools.create_asset("SA_Weapon", folder, u.SoundAttenuation, factory)
log("att props " + ",".join([p for p in dir(att) if "atten" in p.lower() or "setting" in p.lower()]))
settings = None
for prop in ["attenuation", "attenuations", "settings"]:
    try:
        settings = att.get_editor_property(prop)
        log("att prop " + prop + " ok")
        break
    except Exception as exc:
        log("att prop " + prop + " fail " + str(exc))
if settings:
    for key, value in [
        ("attenuate", True),
        ("spatialize", True),
        ("falloff_distance", 4200.0),
        ("d_b_attenuation_at_max", -48.0),
    ]:
        try:
            settings.set_editor_property(key, value)
        except Exception as exc:
            log("att set " + key + " fail " + str(exc))
    try:
        settings.set_editor_property("attenuation_shape_extents", u.Vector(280.0, 0.0, 0.0))
    except Exception as exc:
        log("att extents fail " + str(exc))
    a.save_loaded_asset(att, False)

for wav in sorted(AUDIO.glob("*.wav")):
    import_wav(wav)

log("finish import done")
