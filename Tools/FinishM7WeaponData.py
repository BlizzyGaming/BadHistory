"""Inspect weapon meshes and assign BP_Weapon child CDO asset references."""
import unreal as u

a = u.EditorAssetLibrary


def log(msg):
    u.log("M7WD " + str(msg))


for name in ["SM_M1911", "SM_Revolver", "SM_Shotgun", "SM_Rifle"]:
    mesh = a.load_asset("/Game/Combat/Weapons/Meshes/" + name)
    box = mesh.get_bounding_box()
    sock = None
    try:
        sock = mesh.find_socket("Muzzle")
    except Exception as exc:
        log(name + " find_socket fail " + repr(exc))
    loc = sock.get_editor_property("relative_location") if sock else None
    log(name + " class=" + mesh.get_class().get_name() + " min=" + str(box.min) + " max=" + str(box.max) + " muzzle=" + str(loc))

for path in [
    "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
    "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple",
]:
    sk = a.load_asset(path)
    pa = None
    try:
        pa = sk.get_editor_property("physics_asset")
    except Exception as exc:
        log(path + " pa fail " + repr(exc))
    log(path + " physics=" + str(pa.get_path_name() if pa else None))

sa = a.load_asset("/Game/Combat/Audio/SA_Weapon")
if sa:
    try:
        att = sa.get_editor_property("attenuation")
        log("SA spatialize=" + str(att.get_editor_property("spatialize")) + " inner=" + str(att.get_editor_property("attenuation_shape_extents")) + " falloff=" + str(att.get_editor_property("falloff_distance")) + " db=" + str(att.get_editor_property("d_b_attenuation_at_max")))
    except Exception as exc:
        log("SA fail " + repr(exc))

weapons = {
    "/Game/Combat/BP_Weapon_M1911": {
        "weapon_name": "M1911",
        "slot_index": 1,
        "category": 1,
        "mag_size": 8,
        "damage": 18.0,
        "fire_rate": 0.28,
        "reload_time": 1.8,
        "range": 4500.0,
        "accuracy": 0.92,
        "recoil": 0.55,
        "weapon_mesh": "/Game/Combat/Weapons/Meshes/SM_M1911",
        "weapon_material": "/Game/Combat/Weapons/Materials/M_M1911",
        "fire_sound": "/Game/Combat/Audio/SW_M1911_Fire_Near",
        "fire_sound_far": "/Game/Combat/Audio/SW_M1911_Fire_Far",
        "reload_sound": "/Game/Combat/Audio/SW_M1911_ReloadOut",
        "reload_sound_b": "/Game/Combat/Audio/SW_M1911_ReloadIn",
        "empty_sound": "/Game/Combat/Audio/SW_M1911_Empty",
        "equip_sound": "/Game/Combat/Audio/SW_M1911_Equip",
        "holster_sound": "/Game/Combat/Audio/SW_M1911_Holster",
        "muzzle_forward": 16.81,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
    "/Game/Combat/BP_Weapon_Revolver": {
        "weapon_name": "Revolver",
        "slot_index": 2,
        "category": 2,
        "mag_size": 6,
        "damage": 28.0,
        "fire_rate": 0.55,
        "reload_time": 2.4,
        "range": 3800.0,
        "accuracy": 0.88,
        "recoil": 0.9,
        "weapon_mesh": "/Game/Combat/Weapons/Meshes/SM_Revolver",
        "weapon_material": "/Game/Combat/Weapons/Materials/M_Revolver",
        "fire_sound": "/Game/Combat/Audio/SW_Revolver_Fire_Near",
        "fire_sound_far": "/Game/Combat/Audio/SW_Revolver_Fire_Far",
        "reload_sound": "/Game/Combat/Audio/SW_Revolver_ReloadOpen",
        "reload_sound_b": "/Game/Combat/Audio/SW_Revolver_Reload",
        "empty_sound": "/Game/Combat/Audio/SW_Revolver_Empty",
        "equip_sound": "/Game/Combat/Audio/SW_Revolver_Equip",
        "holster_sound": "/Game/Combat/Audio/SW_M1911_Holster",
        "muzzle_forward": 30.61,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
    "/Game/Combat/BP_Weapon_Shotgun": {
        "weapon_name": "Shotgun",
        "slot_index": 3,
        "category": 3,
        "mag_size": 5,
        "damage": 42.0,
        "fire_rate": 0.9,
        "reload_time": 2.8,
        "range": 1800.0,
        "accuracy": 0.7,
        "recoil": 1.4,
        "weapon_mesh": "/Game/Combat/Weapons/Meshes/SM_Shotgun",
        "weapon_material": "/Game/Combat/Weapons/Materials/M_ShotgunMetal",
        "weapon_material_b": "/Game/Combat/Weapons/Materials/M_ShotgunWood",
        "fire_sound": "/Game/Combat/Audio/SW_Shotgun_Fire_Near",
        "fire_sound_far": "/Game/Combat/Audio/SW_Shotgun_Fire_Far",
        "reload_sound": "/Game/Combat/Audio/SW_Shotgun_ReloadShell",
        "reload_sound_b": "/Game/Combat/Audio/SW_Shotgun_Reload",
        "empty_sound": "/Game/Combat/Audio/SW_Shotgun_Empty",
        "equip_sound": "/Game/Combat/Audio/SW_M1911_Equip",
        "holster_sound": "/Game/Combat/Audio/SW_M1911_Holster",
        "muzzle_forward": 61.59,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
    "/Game/Combat/BP_Weapon_Rifle": {
        "weapon_name": "Rifle",
        "slot_index": 4,
        "category": 4,
        "mag_size": 20,
        "damage": 22.0,
        "fire_rate": 0.14,
        "reload_time": 2.2,
        "range": 7000.0,
        "accuracy": 0.9,
        "recoil": 0.7,
        "weapon_mesh": "/Game/Combat/Weapons/Meshes/SM_Rifle",
        "weapon_material": "/Game/Combat/Weapons/Materials/M_Rifle",
        "weapon_material_b": "/Game/Combat/Weapons/Materials/M_Rifle",
        "fire_sound": "/Game/Combat/Audio/SW_Rifle_Fire_Near",
        "fire_sound_far": "/Game/Combat/Audio/SW_Rifle_Fire_Far",
        "reload_sound": "/Game/Combat/Audio/SW_Rifle_ReloadOut",
        "reload_sound_b": "/Game/Combat/Audio/SW_Rifle_ReloadIn",
        "empty_sound": "/Game/Combat/Audio/SW_Rifle_Empty",
        "equip_sound": "/Game/Combat/Audio/SW_M1911_Equip",
        "holster_sound": "/Game/Combat/Audio/SW_M1911_Holster",
        "muzzle_forward": 61.92,
        "grip_socket": "HandGrip_R",
        "muzzle_socket": "Muzzle",
    },
}

asset_keys = {
    "weapon_mesh",
    "weapon_material",
    "weapon_material_b",
    "fire_sound",
    "fire_sound_far",
    "reload_sound",
    "reload_sound_b",
    "empty_sound",
    "equip_sound",
    "holster_sound",
}

for path, values in weapons.items():
    bp = a.load_asset(path)
    cls = u.load_class(None, path + "." + path.split("/")[-1] + "_C")
    cdo = u.get_default_object(cls) if cls else None
    log(path + " cdo=" + str(bool(cdo)))
    if not cdo:
        continue
    values = dict(values)
    values["fire_attenuation"] = "/Game/Combat/Audio/SA_Weapon"
    values["fire_concurrency"] = "/Game/Combat/Audio/SC_Weapon"
    values["holster_x"] = 10.0
    values["holster_y"] = 12.0
    values["holster_z"] = 2.0
    for key, value in values.items():
        try:
            if key in asset_keys or key in ("fire_attenuation", "fire_concurrency"):
                obj = a.load_asset(value)
                cdo.set_editor_property(key, obj)
            else:
                cdo.set_editor_property(key, value)
            got = cdo.get_editor_property(key)
            log(path.split("/")[-1] + " " + key + "=" + str(got.get_path_name() if hasattr(got, "get_path_name") else got))
        except Exception as exc:
            log(path.split("/")[-1] + " " + key + " fail " + repr(exc))
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)

log("done")
