"""Stop the Silverline and exit with F, then check on-foot look."""
import unreal as u

def log(msg):
    u.log("EXIT " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key A true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key D true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key S true", None)
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
log("pawn=" + str(pawn.get_class().get_name()) + " speed=" + str(round(speed, 1)))
