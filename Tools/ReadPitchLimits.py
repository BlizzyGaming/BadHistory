"""Read live vehicle pitch limits and camera manager pitch bounds."""
import unreal as u

def log(msg):
    u.log("PLIM " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
cam = pc.player_camera_manager
for name in ["look_pitch_min", "look_pitch_max", "LookPitchMin", "LookPitchMax"]:
    try:
        log("pawn " + name + "=" + str(pawn.get_editor_property(name)))
    except Exception as exc:
        log("pawn " + name + " FAIL " + repr(exc))
for name in ["view_pitch_min", "view_pitch_max", "ViewPitchMin", "ViewPitchMax"]:
    try:
        log("cam " + name + "=" + str(cam.get_editor_property(name)))
    except Exception as exc:
        log("cam " + name + " FAIL " + repr(exc))
arm = pawn.get_editor_property("back_spring_arm")
log("arm=" + str(arm.get_editor_property("relative_rotation")))
log("pawn class=" + str(pawn.get_class().get_name()))
# Parent CDO values
cdo = u.get_default_object(u.load_class(None, "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase.BP_VehicleAdvPawnBase_C"))
log("cdo min=" + str(cdo.get_editor_property("look_pitch_min")) + " max=" + str(cdo.get_editor_property("look_pitch_max")))
