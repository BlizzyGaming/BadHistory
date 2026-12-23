"""Pulse one named key during PIE. KEY is replaced by the caller file."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
key = "Two"
try:
    key = KEY
except NameError:
    key = "Two"
if not world:
    u.log("M7K no game world")
else:
    u.SystemLibrary.execute_console_command(world, "Input.+key " + key + " true", None)
    u.log("M7K down " + key)
