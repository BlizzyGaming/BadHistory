"""Stop the car with the handbrake, then exit with F."""
import unreal as u

def log(msg):
    u.log("EXIT4 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.SystemLibrary.execute_console_command(world, "Input.-key S true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key LeftShift true", None)
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
log("speed=" + str(round(speed, 1)) + " pawn=" + str(pawn.get_class().get_name()))
