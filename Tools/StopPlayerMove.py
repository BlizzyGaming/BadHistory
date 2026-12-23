"""Stop leftover player movement and log velocity."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7SM no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7SM before speed=" + str(round(char.get_velocity().length(), 1)) + " loc=" + str(char.get_actor_location()))
    for key in ["W", "A", "S", "D", "LeftShift", "LeftMouseButton", "RightMouseButton", "E"]:
        u.SystemLibrary.execute_console_command(world, "Input.-key " + key + " true", None)
    move = char.get_component_by_class(u.CharacterMovementComponent)
    if move:
        move.stop_movement_immediately()
    u.log("M7SM after speed=" + str(round(char.get_velocity().length(), 1)))
    u.log("M7SM done")
