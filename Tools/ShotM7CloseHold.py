"""Hold a close camera for several ticks, then capture the equipped weapon."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
shot = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_CloseHold.png"
cam_yaw = 42.0
cam_pitch = -4.0
arm = 120.0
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

state = {"n": 0, "handle": None}


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    pawn = u.GameplayStatics.get_player_pawn(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    if pawn:
        try:
            boom = pawn.get_editor_property("camera_boom")
            boom.set_editor_property("target_arm_length", arm)
        except Exception:
            pass
    if pc:
        try:
            pc.set_control_rotation(u.Rotator(0.0, cam_pitch, cam_yaw))
        except Exception:
            pass
    if state["n"] == 8:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, shot)
        u.log("M7CH shot " + shot)
    if state["n"] >= 12 and state["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
        u.log("M7CH done")


if not world:
    u.log("M7CH no world")
else:
    state["handle"] = u.register_slate_post_tick_callback(tick)
    u.log("M7CH armed " + shot)
