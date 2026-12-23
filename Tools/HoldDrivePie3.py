"""Sample steering and pitch clamp, then brake and release keys."""
import unreal as u

def log(msg):
    u.log("HOLD3 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
rot = pawn.get_actor_rotation()
log("speed=" + str(round(speed, 1)) + " yaw=" + str(round(rot.yaw, 1)) + " arm=" + str(arm.get_editor_property("relative_rotation")))
u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key D true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key S true", None)
log("braking")
