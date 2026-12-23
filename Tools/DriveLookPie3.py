"""Sample driving, camera clamp, then brake."""
import unreal as u

def log(msg):
    u.log("DRIVE3 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
log("arm=" + str(arm.get_editor_property("relative_rotation")))
log("cam=" + str(cam.get_camera_rotation()) + " z=" + str(round(cam.get_camera_location().z, 1)))
log("speed=" + str(round(speed, 1)) + " loc=" + str(pawn.get_actor_location()))
move = pawn.get_editor_property("vehicle_movement_component")
try:
    log("steer=" + str(move.get_editor_property("steering_input")) + " throttle=" + str(move.get_editor_property("throttle_input")))
except Exception as exc:
    log("move FAIL " + repr(exc))

local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
brake = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Brake")
for _ in range(20):
    subsystem.inject_input_vector_for_action(brake, u.Vector(1.0, 0.0, 0.0), [], [])
log("injected brake")
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixDrive.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
log("SHOT " + path)
