"""Press F to exit once the car is slow enough."""
import unreal as u

def log(msg):
    u.log("EXIT2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
log("speed=" + str(round(speed, 1)) + " pawn=" + str(pawn.get_class().get_name()))
u.SystemLibrary.execute_console_command(world, "Input.-key S true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key F true", None)
log("pressed F")
