"""Recapture shotgun holds and short walk/fire/reload poses for every firearm."""
import unreal as u

STATE = {"n": 0, "handle": None, "shot": 0}
SHOTS = [
    (3, "idle", 180.0, -10.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_Back.png"),
    (3, "idle", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_Side.png"),
    (3, "idle", 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_TQ.png"),
    (3, "aim", 90.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_Aim.png"),
    (3, "walk", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_Walk.png"),
    (3, "fire", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_Fire.png"),
    (3, "reload", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Shotgun_Reload.png"),
    (1, "walk", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_M1911_Walk.png"),
    (1, "fire", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_M1911_Fire.png"),
    (1, "reload", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_M1911_Reload.png"),
    (1, "aim", 90.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_M1911_Aim.png"),
    (2, "walk", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Revolver_Walk.png"),
    (2, "fire", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Revolver_Fire.png"),
    (2, "reload", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Revolver_Reload.png"),
    (2, "aim", 90.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Revolver_Aim.png"),
    (4, "walk", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Rifle_Walk.png"),
    (4, "fire", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Rifle_Fire.png"),
    (4, "reload", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Rifle_Reload.png"),
    (4, "aim", 90.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Rifle_Aim.png"),
]

def log(msg):
    u.log("M7RH4 " + str(msg))

def release(world):
    for key in ["W", "RightMouseButton", "LeftMouseButton", "R"]:
        u.SystemLibrary.execute_console_command(world, "Input.-key " + key + " true", None)

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    idx = STATE["shot"]
    if idx >= len(SHOTS):
        release(world)
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None
        log("done")
        return
    slot, mode, yaw, pitch, path = SHOTS[idx]
    local = STATE["n"]
    if local == 1:
        release(world)
        pawn.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
        pawn.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
        if pawn.get_editor_property("weapon_slot") != slot or pawn.get_editor_property("holstered"):
            pawn.call_method("SelectWeapon", (slot,))
        pc.set_control_rotation(u.Rotator(0.0, pitch, yaw))
        log("cam slot=" + str(slot) + " mode=" + mode)
    if local == 8:
        if mode == "aim":
            u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
        if mode == "walk":
            u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
        if mode == "fire":
            u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
        if mode == "reload":
            u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if local == 10 and mode in ("fire", "reload"):
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
    if local == 12 and mode == "reload":
        u.SystemLibrary.execute_console_command(world, "Input.+key R true", None)
    if local == 14 and mode == "reload":
        u.SystemLibrary.execute_console_command(world, "Input.-key R true", None)
    if local == 16:
        mesh = pawn.get_editor_property("mesh")
        gun = pawn.get_editor_property("gun_mesh")
        if gun and gun.is_visible():
            grip = (gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length()
            left = (gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()
            shoulder = mesh.get_socket_location("upperarm_l")
            reach = (gun.get_socket_location("LeftGrip") - shoulder).length()
            log("hold slot=" + str(slot) + " mode=" + mode + " Grip-HandGrip_R=" + str(round(grip, 2)) + " LeftGrip-hand_l=" + str(round(left, 2)) + " shoulder-to-left=" + str(round(reach, 2)) + " vel=" + str(round(pawn.get_velocity().length(), 1)) + " aiming=" + str(pawn.get_editor_property("aiming")) + " reloading=" + str(pawn.get_editor_property("reloading")) + " ammo=" + str(pawn.get_editor_property("loaded_ammo")))
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
        log("shot " + path)
    if local >= 18:
        STATE["shot"] += 1
        STATE["n"] = 0

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
