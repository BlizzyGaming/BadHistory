"""Stop PIE after Milestone 7 sampling."""
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("M7STOP in_play=" + str(level.is_in_play_in_editor()))
if level.is_in_play_in_editor():
    level.editor_request_end_play()
    u.log("M7STOP requested")
