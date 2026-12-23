"""Hold throttle and sample speed, then clamp pitch."""
import unreal as u

def log(msg):
    u.log("HOLD " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
log("pawn=" + str(pawn.get_class().get_name()) + " speed=" + str(round(speed, 1)) + " loc=" + str(pawn.get_actor_location()))
u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
log("held W")
