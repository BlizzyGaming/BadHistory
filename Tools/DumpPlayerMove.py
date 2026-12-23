"""Dump on-foot player speed and camera boom."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
if not char:
    u.log("M7MV no character")
else:
    boom = char.get_component_by_class(u.SpringArmComponent)
    cam = char.get_component_by_class(u.CameraComponent)
    u.log("M7MV speed=" + str(round(char.get_velocity().length(), 1)) + " loc=" + str(char.get_actor_location()))
    if boom:
        u.log("M7MV boom=" + str(boom.get_editor_property("target_arm_length")))
    if cam:
        u.log("M7MV fov=" + str(cam.get_editor_property("field_of_view")))
    u.log("M7MV done")
