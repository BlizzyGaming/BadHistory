"""Confirm PIE has stopped."""
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("M7STOP in_play=" + str(level.is_in_play_in_editor()))
