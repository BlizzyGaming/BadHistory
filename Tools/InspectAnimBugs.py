"""Inspect pedestrian animation, driver seating, and available sit/walk assets."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c) if c else None


def log(msg):
    u.log("ANIM " + str(msg))


def dump_mesh(label, mesh):
    if not mesh:
        log(label + " mesh=None")
        return
    for prop in [
        "skeletal_mesh_asset",
        "anim_class",
        "animation_mode",
        "visibility_based_anim_tick_option",
        "enable_update_rate_optimizations",
        "component_tick_enabled",
        "hidden_in_game",
        "collision_enabled",
        "relative_location",
        "relative_rotation",
        "relative_scale3d",
    ]:
        try:
            log(label + " " + prop + "=" + str(mesh.get_editor_property(prop)))
        except Exception as exc:
            log(label + " " + prop + " FAIL " + repr(exc))
    try:
        log(label + " tick_enabled=" + str(mesh.is_component_tick_enabled()))
    except Exception as exc:
        log(label + " tick_enabled FAIL " + repr(exc))


# Current defaults
for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Vehicles/BP_Silverline",
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
]:
    exists = a.does_asset_exist(path)
    log("ASSET " + path + " exists=" + str(exists))
    if not exists:
        continue
    cls = a.load_blueprint_class(path)
    cdo = u.get_default_object(cls)
    try:
        dump_mesh(path.split("/")[-1], cdo.get_editor_property("mesh"))
    except Exception as exc:
        log(path + " mesh FAIL " + repr(exc))

# Pedestrian movement
ped = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
move = ped.get_editor_property("character_movement")
for prop in ["max_walk_speed", "use_rvo_avoidance", "orient_rotation_to_movement", "movement_mode"]:
    try:
        log("PEDMOVE " + prop + "=" + str(move.get_editor_property(prop)))
    except Exception as exc:
        log("PEDMOVE " + prop + " FAIL " + repr(exc))

# AnimBP read
if d:
    for path in [
        "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
        "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
        "/Game/Pedestrians/BP_Pedestrian",
        "/Game/Traffic/BP_TrafficCar",
    ]:
        try:
            dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
            log("READ " + path + " len=" + str(len(dsl or "")))
            text = dsl or ""
            for token in ["GroundSpeed", "Speed", "Velocity", "ShouldMove", "GetVelocity", "ThirdPerson", "TryGetPawnOwner", "BS_Idle_Walk_Run"]:
                if token in text:
                    log("TOKEN " + path.split("/")[-1] + " has " + token)
        except Exception as exc:
            log("READ FAIL " + path + " " + repr(exc))

# Search sit/drive animations
registry = u.AssetRegistryHelpers.get_asset_registry()
assets = registry.get_assets_by_path("/Game", True)
sit = []
for asset in assets:
    name = str(asset.asset_name)
    low = name.lower()
    if any(key in low for key in ["sit", "driv", "seat", "steer"]):
        sit.append(str(asset.package_name))
log("SIT_ASSETS " + str(len(sit)))
for item in sit[:40]:
    log("SIT " + item)

# Vehicle sockets
for mesh_path in [
    "/Game/Vehicles/SportsCar/SKM_SportsCar",
    "/Game/Vehicles/SportsCar/SM_SportsCar",
]:
    if a.does_asset_exist(mesh_path):
        mesh = a.load_asset(mesh_path)
        log("CARMESH " + mesh_path + " class=" + str(mesh.get_class().get_name()))
        try:
            sockets = mesh.get_editor_property("sockets") if hasattr(mesh, "get_editor_property") else None
            log("SOCKETS prop " + str(sockets))
        except Exception as exc:
            log("SOCKETS FAIL " + repr(exc))
        try:
            names = mesh.get_all_socket_names() if hasattr(mesh, "get_all_socket_names") else []
            log("SOCKETNAMES " + str(list(names)))
        except Exception as exc:
            log("SOCKETNAMES FAIL " + repr(exc))

# List sports car folder
for folder in ["/Game/Vehicles/SportsCar", "/Game/VehicleTemplate", "/Game/Characters/Mannequins/Meshes"]:
    if a.does_directory_exist(folder):
        listed = a.list_assets(folder, True, False)
        log("LIST " + folder + " count=" + str(len(listed)))
        for item in listed[:30]:
            log("  " + str(item))

# Skeleton bones for posing
skel_mesh = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
try:
    skeleton = skel_mesh.get_editor_property("skeleton")
    log("SKEL " + str(skeleton))
except Exception as exc:
    log("SKEL FAIL " + repr(exc))
try:
    bones = skel_mesh.get_editor_property("skeleton").get_reference_skeleton() if False else None
except Exception:
    pass
try:
    names = skel_mesh.get_all_socket_names()
    log("MANNY sockets " + str(list(names)[:20]))
except Exception as exc:
    log("MANNY sockets FAIL " + repr(exc))

log("done")
