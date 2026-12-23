"""Equip each firearm and capture idle holds from rear, side, and front cameras."""
import unreal as u

STATE = {"n": 0, "handle": None, "slot": 1, "shot": 0}
SHOTS = [
    (1, 180.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_M1911_Back.png"),
    (1, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_M1911_Side.png"),
    (1, 20.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_M1911_Front.png"),
    (2, 180.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Revolver_Back.png"),
    (2, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Revolver_Side.png"),
    (2, 20.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Revolver_Front.png"),
    (3, 180.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Shotgun_Back.png"),
    (3, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Shotgun_Side.png"),
    (3, 20.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Shotgun_Front.png"),
    (4, 180.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Rifle_Back.png"),
    (4, 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Rifle_Side.png"),
    (4, 20.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R_Rifle_Front.png"),
]

def log(msg):
    u.log("M7RH " + str(msg))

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
        log("cam slot=" + str(slot) + " yaw=" + str(yaw))
    if local == 10:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
        log("shot " + path)
    if local >= 12:
        STATE["shot"] += 1
        STATE["n"] = 0

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
