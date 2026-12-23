"""Inject inverted pitch, yaw, throttle, steer, and brake while driving."""
import unreal as u

def log(msg):
    u.log("DRIVE " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
mouse_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
default_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
log("maps mouse=" + str(subsystem.has_mapping_context(mouse_imc)) + " default=" + str(subsystem.has_mapping_context(default_imc)))

pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
yaw = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookAround")
throttle = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Throttle")
brake = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Brake")
steer = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Steering")
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
log("before arm=" + str(arm.get_editor_property("relative_rotation")) + " camz=" + str(round(cam.get_camera_location().z, 1)))

for _ in range(20):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(10.0, 0.0, 0.0), [], [])
log("injected pitch+")
