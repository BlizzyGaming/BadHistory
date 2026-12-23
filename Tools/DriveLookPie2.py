"""Read camera after pitch, then inject yaw, throttle, steer, and clamp."""
import unreal as u

def log(msg):
    u.log("DRIVE2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
log("after pitch arm=" + str(arm.get_editor_property("relative_rotation")) + " cam=" + str(cam.get_camera_rotation()) + " z=" + str(round(cam.get_camera_location().z, 1)))

local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
yaw = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookAround")
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
throttle = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Throttle")
steer = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Steering")
for _ in range(16):
    subsystem.inject_input_vector_for_action(yaw, u.Vector(8.0, 0.0, 0.0), [], [])
    subsystem.inject_input_vector_for_action(throttle, u.Vector(1.0, 0.0, 0.0), [], [])
    subsystem.inject_input_vector_for_action(steer, u.Vector(0.45, 0.0, 0.0), [], [])
    subsystem.inject_input_vector_for_action(pitch, u.Vector(20.0, 0.0, 0.0), [], [])
log("injected yaw throttle steer clamp")
