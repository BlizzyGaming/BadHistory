"""Read clamp after forced pitch, then test the opposite limit."""
import unreal as u

def log(msg):
    u.log("CLAMPSET2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
rot = arm.get_editor_property("relative_rotation")
log("after up clamp arm=" + str(rot))
log("cam=" + str(cam.get_camera_rotation()) + " z=" + str(round(cam.get_camera_location().z, 1)))
arm.set_relative_rotation(u.Rotator(0.0, 40.0, 0.0), False, False)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
subsystem.inject_input_vector_for_action(pitch, u.Vector(-1.0, 0.0, 0.0), [], [])
log("forced down and injected")
