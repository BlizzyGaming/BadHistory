"""Compile traffic Blueprints, confirm defaults, and dump graphs. Does not play."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M6V " + str(msg))


paths = [
    "/Game/Traffic/BP_TrafficLane",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_StopSign",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Vehicles/BP_VegasMode",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode",
]
for path in paths:
    bp = a.load_asset(path)
    status = b.compile_blueprint(bp)
    log("compiled " + path + " status=" + str(status))
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_m6v.txt")).write_text(dsl, encoding="utf8")
    log("read " + path + " " + str(len(dsl)))

mgr = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficManager"))
for name in ["max_active", "target_count", "min_spawn_distance", "view_spawn_distance", "cull_range", "spawn_height"]:
    log("mgr " + name + "=" + str(mgr.get_editor_property(name)))

car = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficCar"))
for name in ["auto_possess_player", "auto_possess_ai", "vehicle_role"]:
    try:
        log("car " + name + "=" + str(car.get_editor_property(name)))
    except Exception as exc:
        log("car " + name + " FAIL " + repr(exc))

light = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficLight"))
log("light cycle_ns=" + str(light.get_editor_property("cycle_ns")) + " cycle_ew=" + str(light.get_editor_property("cycle_ew")))

# Confirm CityMode still starts pedestrians and now starts traffic.
city = (out / "BP_CityMode_m6v.txt").read_text(encoding="utf8")
log("city_has_population=" + str("BP_Population" in city))
log("city_has_traffic=" + str("BP_TrafficManager" in city))
ped = (out / "BP_Pedestrian_m6v.txt").read_text(encoding="utf8")
log("ped_has_traffic=" + str("BP_TrafficCar" in ped))
log("done")
