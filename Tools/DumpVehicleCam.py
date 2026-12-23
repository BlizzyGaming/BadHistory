"""Dump Silverline chase-camera pitch and speed."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.log("M7CAM pawn=" + str(pawn.get_class().get_name() if pawn else None) + " speed=" + str(round(pawn.get_velocity().length(), 1) if pawn else None))
if pawn and pawn.get_class().get_name().startswith("BP_Silverline"):
    try:
        arm = pawn.get_editor_property("back_spring_arm")
        rot = arm.get_editor_property("relative_rotation")
        u.log("M7CAM arm pitch=" + str(rot.pitch) + " yaw=" + str(rot.yaw) + " roll=" + str(rot.roll))
    except Exception as exc:
        u.log("M7CAM arm err " + repr(exc))
    try:
        u.log("M7CAM pitchmin=" + str(pawn.get_editor_property("look_pitch_min")) + " pitchmax=" + str(pawn.get_editor_property("look_pitch_max")))
    except Exception as exc:
        u.log("M7CAM pitchlim err " + repr(exc))
u.log("M7CAM done")
