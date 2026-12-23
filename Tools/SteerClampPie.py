"""Accelerate, then sample steering yaw and an immediate pitch clamp."""
import unreal as u

def log(msg):
    u.log("STEER " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("start yaw=" + str(round(pawn.get_actor_rotation().yaw, 1)) + " speed=" + str(round((pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5, 1)))
u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key A true", None)
log("held W+A")
