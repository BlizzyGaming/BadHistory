"""Create a temporary playtest map and probe. Does not modify the prototype map."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("PLAY " + str(msg))


# Confirm defaults and mesh settings before play.
ped = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
mesh = ped.get_editor_property("mesh")
log("anim_tick=" + str(mesh.get_editor_property("visibility_based_anim_tick_option")))
log("rvo=" + str(ped.get_editor_property("character_movement").get_editor_property("use_rvo_avoidance")))
log("pause_min=" + str(ped.get_editor_property("pause_min")))
log("look_range=" + str(ped.get_editor_property("look_range")))

for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Vehicles/BP_Silverline",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
]:
    b.compile_blueprint(a.load_asset(path))
    log("compiled " + path)

probe_path = "/Game/Developers/WalkerQA/TEMP_Play"
if not a.does_asset_exist(probe_path):
    factory = u.BlueprintFactory()
    factory.set_editor_property("parent_class", u.Actor)
    bp = u.AssetToolsHelpers.get_asset_tools().create_asset("TEMP_Play", "/Game/Developers/WalkerQA", u.Blueprint, factory)
    a.save_loaded_asset(bp)

source = "(event `self.ReceiveBeginPlay`\n"
def cmd(msg):
    global source
    source += ' (`KismetSystemLibrary.ExecuteConsoleCommand` "' + msg + '" null)\n'

# Wait for delayed nearby spawns, then sample, talk, walk away, drive, horn, exit.
steps = [
    (3.2, ""),
    (0.4, "+E"),
    (0.25, "-E"),
    (0.8, ""),
    (0.3, "+W"),
    (1.1, "-W"),
    (0.4, ""),
    (0.3, "+F"),
    (0.25, "-F"),
    (0.4, "+H"),
    (0.25, "-H"),
    (0.7, "+W"),
    (1.4, "-W +LeftShift"),
    (0.8, "-LeftShift"),
    (0.4, "+F"),
    (0.3, "-F"),
    (1.2, ""),
]
for dt, actions in steps:
    source += " (`KismetSystemLibrary.Delay` " + str(dt) + ")\n"
    for line in [
        "BP_Population_C Caption",
        "BP_Population_C Speaker",
        "BP_ThirdPersonPlayerController_C Pawn",
        "BP_Pedestrian_C Talking",
        "BP_Pedestrian_C ReactionCode",
        "BP_Pedestrian_C Arrived",
        "BP_Pedestrian_C Personality",
        "BP_Pedestrian_C WalkPace",
        "BP_Pedestrian_C NpcRole",
        "CapsuleComponent RelativeLocation",
        "BP_WalkRoute_C Resident",
    ]:
        cmd("getall " + line)
    for key in actions.split():
        cmd("Input." + key[0] + "key " + key[1:] + " true")
source += ")"

bp = a.load_asset(probe_path)
result = d.call_method("Write", (probe_path, source, ""))
b.compile_blueprint(bp)
assert a.save_loaded_asset(bp, False)
log("probe written " + str(len(result.get_editor_property("dsl"))))

world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
actors.spawn_actor_from_class(a.load_blueprint_class(probe_path), u.Vector())
assert u.EditorLoadingAndSavingUtils.save_map(world, "/Game/Developers/WalkerQA/Play")
log("saved temp map")
