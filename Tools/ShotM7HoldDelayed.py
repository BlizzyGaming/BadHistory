"""Orbit the camera, wait for the boom to settle, then capture the current hold."""
import unreal as u

STATE = {"n": 0, "handle": None}
SHOT = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_Hold.png"
CAM_YAW = 72.0
CAM_PITCH = -10.0
try:
    SHOT = SHOTPATH
except NameError:
    pass
try:
    CAM_YAW = YAW
except NameError:
    pass

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pc = u.GameplayStatics.get_player_controller(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    if STATE["n"] == 1:
        pc.set_control_rotation(u.Rotator(0.0, CAM_PITCH, CAM_YAW))
        u.log("M7HD cam slot=" + str(pawn.get_editor_property("weapon_slot")) + " yaw=" + str(CAM_YAW))
    if STATE["n"] == 10:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT)
        u.log("M7HD shot " + SHOT)
    if STATE["n"] >= 12 and STATE["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(STATE["handle"])
        except Exception:
            pass
        STATE["handle"] = None
        u.log("M7HD done")

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
