"""Press F to enter or exit the nearby Silverline."""
import unreal as u

def log(msg):
    u.log("PRESSF " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
player = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn before=" + str(player.get_class().get_name() if player else None))
u.SystemLibrary.execute_console_command(world, "Input.+key F true", None)
log("pressed F")
