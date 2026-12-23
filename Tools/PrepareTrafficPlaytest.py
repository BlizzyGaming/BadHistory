"""Create a temporary traffic playtest map and probe. Does not modify the prototype map."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("TPLAY " + str(msg))


for path in [
    "/Game/Traffic/BP_TrafficLane",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_StopSign",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Vehicles/BP_Silverline",
]:
    b.compile_blueprint(a.load_asset(path))
    log("compiled " + path)

probe_path = "/Game/Developers/TrafficQA/TEMP_Traffic"
if not a.does_asset_exist("/Game/Developers/TrafficQA"):
    u.EditorAssetLibrary.make_directory("/Game/Developers/TrafficQA")
if a.does_asset_exist(probe_path):
    a.delete_asset(probe_path)
factory = u.BlueprintFactory()
factory.set_editor_property("parent_class", u.Actor)
bp = u.AssetToolsHelpers.get_asset_tools().create_asset("TEMP_Traffic", "/Game/Developers/TrafficQA", u.Blueprint, factory)
a.save_loaded_asset(bp)

source = "(event `self.ReceiveBeginPlay`\n"


def cmd(msg):
    global source
    source += ' (`KismetSystemLibrary.ExecuteConsoleCommand` "' + msg + '" null)\n'


def sample():
    for line in [
        "BP_TrafficManager_C ActiveCount",
        "BP_TrafficManager_C TargetCount",
        "BP_TrafficManager_C SpawnCursor",
        "BP_TrafficCar_C Personality",
        "BP_TrafficCar_C CruiseSpeed",
        "BP_TrafficCar_C DesiredSpeed",
        "BP_TrafficCar_C StuckTime",
        "BP_TrafficCar_C BlockedTime",
        "BP_TrafficCar_C CurrentLane",
        "BP_TrafficCar_C TargetPoint",
        "BP_TrafficCar_C LastPoint",
        "BP_TrafficLight_C Phase",
        "BP_StopSign_C",
        "BP_Pedestrian_C ReactionCode",
        "BP_Silverline_C ExitSpeed",
        "BP_ThirdPersonPlayerController_C Pawn",
        "CapsuleComponent RelativeLocation",
    ]:
        cmd("getall " + line)


# Let traffic spawn, sample movement, block a lane on foot, enter a car, honk, exit.
steps = [
    (4.0, ""),
    (4.0, ""),
    (4.0, ""),
    (0.2, "BLOCK"),
    (3.0, ""),
    (0.3, "+F"),
    (0.25, "-F"),
    (0.4, "+H"),
    (0.25, "-H"),
    (0.8, "+W"),
    (1.2, "-W"),
    (0.4, "+F"),
    (0.3, "-F"),
    (2.0, ""),
]
for dt, actions in steps:
    source += " (`KismetSystemLibrary.Delay` " + str(dt) + ")\n"
    if actions == "BLOCK":
        source += " (bind hero (`GameplayStatics.GetPlayerPawn` 0))\n"
        source += " (if (`KismetSystemLibrary.IsValid` hero)\n"
        source += "   (`Actor.K2_TeleportTo` hero (550.0 -4200.0 120.0) (struct)))\n"
    sample()
    if actions not in ("", "BLOCK"):
        for key in actions.split():
            cmd("Input." + key[0] + "key " + key[1:] + " true")
source += ")"

bp = a.load_asset(probe_path)
result = d.call_method("Write", (probe_path, source, ""))
b.compile_blueprint(bp)
assert a.save_loaded_asset(bp, False)
log("probe written " + str(len(result.get_editor_property("dsl"))))

if a.does_asset_exist("/Game/Developers/TrafficQA/Play"):
    a.delete_asset("/Game/Developers/TrafficQA/Play")
world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
actors.spawn_actor_from_class(a.load_blueprint_class(probe_path), u.Vector())
assert u.EditorLoadingAndSavingUtils.save_map(world, "/Game/Developers/TrafficQA/Play")
u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
log("saved temp map")
