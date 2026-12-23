"""Capture open-space idle holds from rear, side, and three-quarter cameras."""
import unreal as u

STATE = {"n": 0, "handle": None, "shot": 0}
SHOTS = [
    (1, 180.0, -10.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_M1911_Back.png"),
    (1, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_M1911_Side.png"),
    (1, 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_M1911_TQ.png"),
    (2, 180.0, -10.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Revolver_Back.png"),
    (2, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Revolver_Side.png"),
    (2, 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Revolver_TQ.png"),
    (3, 180.0, -10.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Shotgun_Back.png"),
    (3, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Shotgun_Side.png"),
    (3, 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Shotgun_TQ.png"),
    (4, 180.0, -10.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Rifle_Back.png"),
    (4, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Rifle_Side.png"),
    (4, 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R2_Rifle_TQ.png"),
]

def log(msg):
    u.log("M7RH2 " + str(msg))

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    idx = STATE["shot"]
    if idx >= len(SHOTS):
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None
        log("done")
        return
    slot, yaw, pitch, path = SHOTS[idx]
    local = STATE["n"]
    if local == 1:
        if pawn.get_editor_property("weapon_slot") != slot or pawn.get_editor_property("holstered"):
            pawn.call_method("SelectWeapon", (slot,))
        pc.set_control_rotation(u.Rotator(0.0, pitch, yaw))
        log("cam slot=" + str(slot) + " yaw=" + str(yaw) + " loc=" + str(pawn.get_actor_location()))
    if local == 10:
        mesh = pawn.get_editor_property("mesh")
        gun = pawn.get_editor_property("gun_mesh")
        if gun and gun.is_visible():
            log("hold Grip-HandGrip_R=" + str(round((gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length(), 2)) + " LeftGrip-hand_l=" + str(round((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length(), 2)))
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
        log("shot " + path)
    if local >= 12:
        STATE["shot"] += 1
        STATE["n"] = 0

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
