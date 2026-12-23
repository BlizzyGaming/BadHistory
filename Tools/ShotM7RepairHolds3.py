"""Capture post-repair idle, aim, walk, and fire holds for every firearm."""
import unreal as u

STATE = {"n": 0, "handle": None, "shot": 0}
# slot, mode, yaw, pitch, path
SHOTS = []
for slot, name in ((1, "M1911"), (2, "Revolver"), (3, "Shotgun"), (4, "Rifle")):
    SHOTS.append((slot, "idle", 180.0, -10.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R3_" + name + "_Back.png"))
    SHOTS.append((slot, "idle", 90.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R3_" + name + "_Side.png"))
    SHOTS.append((slot, "idle", 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R3_" + name + "_TQ.png"))
    SHOTS.append((slot, "aim", 140.0, -6.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R3_" + name + "_Aim.png"))
    SHOTS.append((slot, "walk", 140.0, -8.0, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R3_" + name + "_Walk.png"))

def log(msg):
    u.log("M7RH3 " + str(msg))

def release(world):
    for key in ["W", "RightMouseButton", "LeftMouseButton"]:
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
        if mode == "aim":
            u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
        if mode == "walk":
            u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
        pc.set_control_rotation(u.Rotator(0.0, pitch, yaw))
        log("cam slot=" + str(slot) + " mode=" + mode + " yaw=" + str(yaw))
    if local == 12:
        mesh = pawn.get_editor_property("mesh")
        gun = pawn.get_editor_property("gun_mesh")
        if gun and gun.is_visible():
            grip = (gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length()
            left = (gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()
            fwd = gun.get_forward_vector().dot(pawn.get_actor_forward_vector())
            log("hold slot=" + str(slot) + " mode=" + mode + " Grip-HandGrip_R=" + str(round(grip, 2)) + " LeftGrip-hand_l=" + str(round(left, 2)) + " gunfwd=" + str(round(fwd, 2)) + " vel=" + str(round(pawn.get_velocity().length(), 1)) + " aiming=" + str(pawn.get_editor_property("aiming")))
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
        log("shot " + path)
    if local >= 14:
        STATE["shot"] += 1
        STATE["n"] = 0

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
