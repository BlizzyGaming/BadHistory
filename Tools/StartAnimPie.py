"""Start PIE on the prototype map for animation and seating checks."""
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("PIESTART in_play=" + str(level.is_in_play_in_editor()))
if not level.is_in_play_in_editor():
    level.editor_request_begin_play()
    u.log("PIESTART requested")
else:
    u.log("PIESTART already playing")
