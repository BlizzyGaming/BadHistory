"""Stop PIE and confirm the prototype map was not dirtied by the animation checks."""
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("PIESTOP in_play=" + str(level.is_in_play_in_editor()))
if level.is_in_play_in_editor():
    level.editor_request_end_play()
    u.log("PIESTOP requested")
u.log("PIESTOP dirty=" + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
