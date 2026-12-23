"""Read pitch clamp, release drive keys, and stop."""
import unreal as u

def log(msg):
    u.log("STEER3 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
pc = u.GameplayStatics.get_player_controller(world, 0)
cam = pc.player_camera_manager
log("arm=" + str(arm.get_editor_property("relative_rotation")))
log("cam=" + str(cam.get_camera_rotation()) + " z=" + str(round(cam.get_camera_location().z, 1)))
log("roll_ok=" + str(abs(arm.get_editor_property("relative_rotation").roll) < 1.0))
u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key A true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key S true", None)
log("braking to exit")
