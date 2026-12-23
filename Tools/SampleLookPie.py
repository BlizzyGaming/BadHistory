"""Sample vehicle camera after look injection and capture screenshots."""
import unreal as u

def log(msg):
    u.log("CAMSAMP " + str(msg)[:1200])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
log("arm=" + str(arm.get_editor_property("relative_rotation")))
log("cam loc=" + str(cam.get_camera_location()) + " rot=" + str(cam.get_camera_rotation()))
log("speed=" + str(pawn.get_velocity()))

local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
yaw = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookAround")
throttle = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Throttle")
brake = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Brake")
steer = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Steering")

# Keep applying look so the spring arm moves across frames.
for _ in range(8):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(8.0, 0.0, 0.0), [], [])
    subsystem.inject_input_vector_for_action(yaw, u.Vector(6.0, 0.0, 0.0), [], [])
log("injected extra pitch/yaw")
log("arm now=" + str(arm.get_editor_property("relative_rotation")))

try:
    path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixLook.png"
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
    log("SHOT " + path)
except Exception as exc:
    log("SHOT FAIL " + repr(exc))
log("done")
