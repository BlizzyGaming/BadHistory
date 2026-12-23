"""Teleport the player near the settled pedestrian body for a death screenshot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    dest = u.Vector(-420.0, -2680.0, 120.0)
    try:
        dest = DEST
    except NameError:
        dest = u.Vector(-420.0, -2680.0, 120.0)
    char.set_actor_location(dest, False, True)
    u.log("M7TP loc=" + str(char.get_actor_location()))
