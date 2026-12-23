"""Set a side camera and capture a grip screenshot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
shot = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_Shot.png"
cam_yaw = 72.0
cam_pitch = -8.0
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
if world:
    pc = u.GameplayStatics.get_player_controller(world, 0)
    try:
        pc.set_control_rotation(u.Rotator(0.0, cam_pitch, cam_yaw))
        u.log("M7CAM set yaw=" + str(cam_yaw))
    except Exception as exc:
        u.log("M7CAM fail " + repr(exc))
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, shot)
    u.log("M7CAM shot " + shot)
else:
    u.log("M7CAM no world")
