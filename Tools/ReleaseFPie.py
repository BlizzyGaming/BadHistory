"""Release F after enter or exit."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    u.SystemLibrary.execute_console_command(world, "Input.-key F true", None)
    u.log("PRESSF released F")
