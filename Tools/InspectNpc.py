"""Read-only inspection of pedestrian Blueprints, defaults, and navigation. Does not save."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
out = []


def log(msg):
    out.append(str(msg))
    u.log("INSPECT " + str(msg))


paths = [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Vehicles/BP_VegasMode",
    "/Game/Vehicles/BP_DriveHUD",
    "/Game/Vehicles/BP_Silverline",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode",
    "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
]

for path in paths:
    exists = a.does_asset_exist(path)
    log("ASSET " + path + " exists=" + str(exists))
    if not exists:
        continue
    obj = a.load_asset(path)
    try:
        b.compile_blueprint(obj)
        log("COMPILE_OK " + path)
    except Exception as exc:
        log("COMPILE_FAIL " + path + " " + repr(exc))

ped_cls = a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian")
ped = u.get_default_object(ped_cls)
for prop in [
    "auto_possess_ai",
    "ai_controller_class",
    "auto_possess_player",
]:
    try:
        log("PED " + prop + "=" + str(ped.get_editor_property(prop)))
    except Exception as exc:
        log("PED " + prop + " FAIL " + repr(exc))

mesh = ped.get_editor_property("mesh")
for prop in [
    "skeletal_mesh_asset",
    "anim_class",
    "animation_mode",
    "visibility_based_anim_tick_option",
]:
    try:
        log("MESH " + prop + "=" + str(mesh.get_editor_property(prop)))
    except Exception as exc:
        log("MESH " + prop + " FAIL " + repr(exc))

move = ped.get_editor_property("character_movement")
for prop in [
    "max_walk_speed",
    "use_rvo_avoidance",
    "avoidance_consideration_radius",
    "orient_rotation_to_movement",
]:
    try:
        log("MOVE " + prop + "=" + str(move.get_editor_property(prop)))
    except Exception as exc:
        log("MOVE " + prop + " FAIL " + repr(exc))

for path, props in [
    ("/Game/Pedestrians/BP_Population", ["strip_count", "district_count", "spawn_range", "cull_range"]),
    ("/Game/Pedestrians/BP_CityMode", ["hud_class", "default_pawn_class"]),
    ("/Game/Pedestrians/BP_StreetHUD", []),
]:
    cls = a.load_blueprint_class(path)
    cdo = u.get_default_object(cls)
    for prop in props:
        try:
            log(path.split("/")[-1] + " " + prop + "=" + str(cdo.get_editor_property(prop)))
        except Exception as exc:
            log(path.split("/")[-1] + " " + prop + " FAIL " + repr(exc))

world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
log("MAP loaded=" + str(bool(world)))
nav = u.NavigationSystemV1
starts = [
    (-1600, -3000, 15),
    (-1600, -2800, 111),
    (1600, -3600, 111),
    (-1600, -1000, 111),
    (1600, 1000, 111),
    (-4800, -1200, 111),
    (11000, -2900, 111),
    (-11000, 9400, 111),
]
for x, y, z in starts:
    projected = nav.project_point_to_navigation(world, u.Vector(x, y, z), None, None, u.Vector(200, 200, 400))
    log("NAVPROJECT " + str((x, y, z)) + " -> " + str(projected))

routes = [
    ((-1600, -2800, 111), (-1600, -4600, 111)),
    ((1600, -3600, 111), (1650, -1800, 111)),
    ((-1600, -1000, 111), (1600, -1000, 111)),
    ((1600, 1000, 111), (-1600, 1000, 111)),
    ((-1450, 1400, 111), (-1450, -1400, 111)),
    ((1450, -1400, 111), (1450, 1400, 111)),
    ((-4800, -1200, 111), (-2400, -1200, 111)),
    ((11000, -2900, 111), (11000, -8200, 111)),
    ((-11000, 9400, 111), (-11000, 5500, 111)),
    ((-1600, -3000, 15), (1600, -3000, 15)),
]
ok = 0
for i, (s, e) in enumerate(routes):
    path = nav.find_path_to_location_synchronously(world, u.Vector(*s), u.Vector(*e))
    valid = bool(path and path.is_valid() and not path.is_partial())
    ok += int(valid)
    log("PATH " + str(i) + " valid=" + str(valid) + " partial=" + str(path.is_partial() if path else None))
log("PATHS_OK " + str(ok) + "/" + str(len(routes)))

report = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\InspectNpc.txt"
with open(report, "w", encoding="utf-8") as handle:
    handle.write("\n".join(out))
u.log("INSPECT WROTE " + report)
