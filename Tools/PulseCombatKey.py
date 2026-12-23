"""Pulse one combat or movement key during PIE."""
import unreal as u
import sys

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
key = "Two"
# key is patched by caller via KEY constant below if present
try:
    key = KEY
except NameError:
    key = "Two"
if not world:
    u.log("M7K no game world")
else:
    u.SystemLibrary.execute_console_command(world, "Input.+key " + key + " true", None)
    u.log("M7K down " + key)
