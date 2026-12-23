"""Return the player to the Strip and sample pedestrian flee speeds."""
import unreal as u

def log(msg):
    u.log("PIES8 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
player = u.GameplayStatics.get_player_pawn(world, 0)
player.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
log("returned player to start")
