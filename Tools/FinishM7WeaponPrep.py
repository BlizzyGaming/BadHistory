"""Reimport oriented shotgun, add muzzle sockets, create fire concurrency."""
import unreal as u
from pathlib import Path

ROOT = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads")
a = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()


def log(msg):
    u.log("M7W " + str(msg))


def import_static(src, dest_name):
    task = u.AssetImportTask()
    task.filename = str(src)
    task.destination_path = "/Game/Combat/Weapons/Meshes"
    task.destination_name = dest_name
    task.replace_existing = True
    task.automated = True
    task.save = True
    options = u.FbxImportUI()
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", False)
    options.set_editor_property("import_animations", False)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    try:
        options.set_editor_property("mesh_type_to_import", u.FBXImportType.FBXIT_STATIC_MESH)
    except Exception as exc:
        log("mesh type fail " + str(exc))
    data = options.get_editor_property("static_mesh_import_data")
    data.set_editor_property("combine_meshes", True)
    data.set_editor_property("auto_generate_collision", False)
    task.options = options
    tools.import_asset_tasks([task])
    mesh = a.load_asset("/Game/Combat/Weapons/Meshes/" + dest_name)
    log("mesh " + dest_name + " class=" + (mesh.get_class().get_name() if mesh else "none"))
    return mesh


def add_muzzle(mesh, loc):
    if not mesh:
        return
    try:
        existing = mesh.find_socket("Muzzle")
        if existing:
            existing.set_editor_property("relative_location", loc)
            log("updated muzzle " + mesh.get_name())
        else:
            sock = u.StaticMeshSocket()
            sock.set_editor_property("socket_name", "Muzzle")
            sock.set_editor_property("relative_location", loc)
            mesh.add_socket(sock)
            log("added muzzle " + mesh.get_name())
    except Exception as exc:
        log("muzzle fail " + mesh.get_name() + " " + repr(exc))
    a.save_loaded_asset(mesh, False)


shot = import_static(ROOT / "combined/SM_Shotgun.fbx", "SM_Shotgun")
if shot:
    metal = a.load_asset("/Game/Combat/Weapons/Materials/M_ShotgunMetal")
    wood = a.load_asset("/Game/Combat/Weapons/Materials/M_ShotgunWood")
    try:
        shot.set_material(0, metal)
        shot.set_material(1, wood)
    except Exception as exc:
        log("shot mats fail " + str(exc))
    box = shot.get_bounding_box()
    log("shot box min=" + str(box.min) + " max=" + str(box.max))
    a.save_loaded_asset(shot, False)

guns = {
    "SM_M1911": None,
    "SM_Revolver": None,
    "SM_Shotgun": None,
    "SM_Rifle": None,
}
for name in list(guns):
    mesh = a.load_asset("/Game/Combat/Weapons/Meshes/" + name)
    guns[name] = mesh
    if not mesh:
        log("missing " + name)
        continue
    box = mesh.get_bounding_box()
    # Place muzzle just past the forward-most point, slightly above origin.
    loc = u.Vector(box.max.x + 0.4, 0.0, max(1.0, (box.min.z + box.max.z) * 0.35))
    add_muzzle(mesh, loc)
    log(name + " muzzle=" + str(loc) + " min=" + str(box.min) + " max=" + str(box.max))

rifle = guns["SM_Rifle"]
mat = a.load_asset("/Game/Combat/Weapons/Materials/M_Rifle")
if rifle and mat:
    rifle.set_material(0, mat)
    rifle.set_material(1, mat)
    a.save_loaded_asset(rifle, False)

# Concurrency to keep stacked gunshots from clipping.
conc_path = "/Game/Combat/Audio/SC_Weapon"
if not a.does_asset_exist(conc_path):
    factory = None
    try:
        factory = u.SoundConcurrencyFactory()
    except Exception as exc:
        log("conc factory fail " + str(exc))
    try:
        conc = tools.create_asset("SC_Weapon", "/Game/Combat/Audio", u.SoundConcurrency, factory)
        log("created concurrency " + str(bool(conc)))
    except Exception as exc:
        log("create concurrency fail " + str(exc))
        conc = None
else:
    conc = a.load_asset(conc_path)
if conc:
    try:
        settings = conc.get_editor_property("concurrency")
        settings.set_editor_property("max_count", 4)
        try:
            settings.set_editor_property("resolution_rule", u.MaxConcurrentResolutionRule.STOP_OLDEST)
        except Exception:
            try:
                settings.set_editor_property("resolution_rule", u.MaxConcurrentResolutionRule.STOP_FARTHEST_THEN_OLDEST)
            except Exception as exc:
                log("resolution rule fail " + str(exc))
        conc.set_editor_property("concurrency", settings)
        a.save_loaded_asset(conc, False)
        log("concurrency max=" + str(settings.get_editor_property("max_count")))
    except Exception as exc:
        log("concurrency setup fail " + repr(exc))

u.log("M7W prep done")
