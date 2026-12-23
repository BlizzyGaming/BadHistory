"""Compile NPC Blueprints, confirm defaults, and recheck prototype navigation paths."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M5V " + str(msg))


for path in [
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
]:
    bp = a.load_asset(path)
    b.compile_blueprint(bp)
    log("compiled " + path)

ped = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
mesh = ped.get_editor_property("mesh")
log("anim_tick=" + str(mesh.get_editor_property("visibility_based_anim_tick_option")))
log("rvo=" + str(ped.get_editor_property("character_movement").get_editor_property("use_rvo_avoidance")))
log("pause_min=" + str(ped.get_editor_property("pause_min")))
log("pause_max=" + str(ped.get_editor_property("pause_max")))
log("look_range=" + str(ped.get_editor_property("look_range")))
log("npc_role=" + str(ped.get_editor_property("npc_role")))
route = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_WalkRoute"))
log("min_spawn=" + str(route.get_editor_property("min_spawn_distance")))
log("view_spawn=" + str(route.get_editor_property("view_spawn_distance")))
pop = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Population"))
log("prompt=" + str(pop.get_editor_property("prompt_range")))
log("talk=" + str(pop.get_editor_property("talk_duration")))
log("leave=" + str(pop.get_editor_property("talk_leave_range")))

world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
V = u.Vector
failed = 0
routes = [
    (-16, -28, -16, -46),
    (16, -36, 16, -15),
    (-16, 32, -16, 14),
    (16, 36, 16, 16),
    (-16, -10, 16, -10),
    (16, 10, -16, 10),
    (-14.5, 14, -14.5, -14),
    (14.5, -14, 14.5, 14),
    (-16, -92, -16, -61),
    (16, -61, 16, -40),
]
for i, (x, y, xx, yy) in enumerate(routes):
    path = u.NavigationSystemV1.find_path_to_location_synchronously(world, V(x * 100, y * 100, 13), V(xx * 100, yy * 100, 13))
    ok = bool(path and path.is_valid() and not path.is_partial())
    log("path " + str(i) + " " + str(ok))
    if not ok:
        failed += 1
log("nav_failed " + str(failed))
