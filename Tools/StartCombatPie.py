"""Start PIE on the prototype map for Milestone 7 combat checks."""
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
u.log("M7PIE map=" + str(world.get_path_name() if world else None) + " in_play=" + str(level.is_in_play_in_editor()))
if not level.is_in_play_in_editor():
    level.editor_request_begin_play()
    u.log("M7PIE requested")
else:
    u.log("M7PIE already playing")
