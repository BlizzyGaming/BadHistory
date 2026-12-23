"""Read pitch clamp, stop injection, brake, and exit the vehicle."""
import unreal as u

def log(msg):
    u.log("CLAMP2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
rot = arm.get_editor_property("relative_rotation")
log("arm=" + str(rot))
log("cam=" + str(cam.get_camera_rotation()) + " z=" + str(round(cam.get_camera_location().z, 1)))
log("within limits=" + str(-35.05 <= rot.pitch <= 25.05) + " roll=" + str(round(rot.roll, 3)))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
try:
    subsystem.stop_continuous_input_injection_for_action(pitch)
    log("continuous stopped")
except Exception as exc:
    log("stop FAIL " + repr(exc))
u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key A true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key S true", None)
log("braking")
