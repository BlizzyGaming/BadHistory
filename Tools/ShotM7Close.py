"""Pull the follow camera in and capture the equipped weapon."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
shot = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_Close.png"
cam_yaw = 55.0
cam_pitch = -6.0
arm = 145.0
try:
    shot = SHOT
except NameError:
    pass
try:
    cam_yaw = CAM_YAW
except NameError:
    pass
try:
    cam_pitch = CAM_PITCH
except NameError:
    pass
try:
    arm = ARM
except NameError:
    pass

if not world:
    u.log("M7CL no world")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    try:
        boom = pawn.get_editor_property("camera_boom")
        boom.set_editor_property("target_arm_length", arm)
        u.log("M7CL arm=" + str(arm))
    except Exception as exc:
        u.log("M7CL boom fail " + repr(exc))
    try:
        pc.set_control_rotation(u.Rotator(0.0, cam_pitch, cam_yaw))
    except Exception as exc:
        u.log("M7CL cam fail " + repr(exc))
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, shot)
    u.log("M7CL shot " + shot)
