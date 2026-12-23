"""Review live combat graphs, sockets, grip vars, PIE state, and weapon mesh bounds."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("M7RV in_play=" + str(level.is_in_play_in_editor()))

paths = [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_CombatShot",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
]
for path in paths:
    try:
        dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
        (out / (path.split("/")[-1] + "_m7rv.txt")).write_text(dsl, encoding="utf8")
        u.log("M7RV " + path + " len=" + str(len(dsl))
              + " shot=" + str("BP_CombatShot" in dsl)
              + " query2=" + str("TraceTypeQuery2" in dsl)
              + " lemon=" + str("Lemon" in dsl or "yellow" in dsl.lower())
              + " cone=" + str("0.94" in dsl)
              + " lefthand=" + str("LeftHandIK" in dsl)
              + " grip=" + str("GripX" in dsl))
    except Exception as exc:
        u.log("M7RV read fail " + path + " " + repr(exc))

# Weapon meshes and sockets
for mesh_path in [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
]:
    mesh = a.load_asset(mesh_path)
    if not mesh:
        u.log("M7RV missing " + mesh_path)
        continue
    try:
        bounds = mesh.get_bounds()
        u.log("M7RV mesh " + mesh.get_name() + " origin=" + str(bounds.origin) + " extent=" + str(bounds.box_extent))
    except Exception as exc:
        u.log("M7RV bounds fail " + mesh_path + " " + repr(exc))
    for sock_name in ("Muzzle", "Grip", "LeftGrip"):
        try:
            sock = mesh.find_socket(sock_name)
            if sock:
                u.log("M7RV sock " + mesh.get_name() + " " + sock_name
                      + " loc=" + str(sock.relative_location)
                      + " rot=" + str(sock.relative_rotation)
                      + " scale=" + str(sock.relative_scale))
            else:
                u.log("M7RV sock " + mesh.get_name() + " " + sock_name + " missing")
        except Exception as exc:
            u.log("M7RV sock fail " + mesh.get_name() + " " + sock_name + " " + repr(exc))

# Mannequin sockets
for sk_path in [
    "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
    "/Game/Characters/Mannequins/Meshes/SK_Mannequin",
]:
    sk = a.load_asset(sk_path)
    if not sk:
        u.log("M7RV missing sk " + sk_path)
        continue
    for sock_name in ("HandGrip_R", "HandGrip_L"):
        try:
            sock = sk.find_socket(sock_name)
            if sock:
                u.log("M7RV sk " + sk.get_name() + " " + sock_name
                      + " bone=" + str(sock.bone_name)
                      + " loc=" + str(sock.relative_location)
                      + " rot=" + str(sock.relative_rotation))
            else:
                u.log("M7RV sk " + sk.get_name() + " " + sock_name + " missing")
        except Exception as exc:
            u.log("M7RV sk sock fail " + sock_name + " " + repr(exc))

# Character CDO grip vars
try:
    bp = a.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
    cdo = u.get_default_object(bp.generated_class())
    for name in ("grip_x", "grip_y", "grip_z", "left_grip_x", "left_grip_z", "left_hand_ik", "handling_profile", "pellet_count"):
        try:
            u.log("M7RV cdo " + name + "=" + str(cdo.get_editor_property(name)))
        except Exception as exc:
            u.log("M7RV cdo " + name + " fail " + repr(exc))
except Exception as exc:
    u.log("M7RV cdo fail " + repr(exc))

# Weapon child CDOs
for wpath in [
    "/Game/Combat/BP_Weapon_M1911",
    "/Game/Combat/BP_Weapon_Revolver",
    "/Game/Combat/BP_Weapon_Shotgun",
    "/Game/Combat/BP_Weapon_Rifle",
]:
    try:
        bp = a.load_asset(wpath)
        cdo = u.get_default_object(bp.generated_class())
        vals = []
        for name in ("grip_pitch", "grip_yaw", "grip_roll", "muzzle_forward", "weapon_name"):
            try:
                vals.append(name + "=" + str(cdo.get_editor_property(name)))
            except Exception:
                vals.append(name + "=missing")
        u.log("M7RV weapon " + wpath.split("/")[-1] + " " + " ".join(vals))
    except Exception as exc:
        u.log("M7RV weapon fail " + wpath + " " + repr(exc))

# ABP variables
try:
    bp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
    names = [str(v) for v in u.BlueprintEditorLibrary.get_blueprint_variable_names(bp)] if hasattr(u.BlueprintEditorLibrary, "get_blueprint_variable_names") else []
    u.log("M7RV abp vars=" + ",".join(names)[:500])
except Exception as exc:
    u.log("M7RV abp fail " + repr(exc))

u.log("M7RV done")
