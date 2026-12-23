"""Walk, run, reload, and holster while sampling weapon visibility and left-hand distance."""
import unreal as u

STATE = {"n": 0, "handle": None}

def log(msg):
    u.log("M7MH " + str(msg))

def sample(tag, world):
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    vel = pawn.get_velocity().length()
    dist = -1.0
    if gun and gun.is_visible():
        dist = (gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()
    log(tag + " slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " reloading=" + str(pawn.get_editor_property("reloading")) + " ammo=" + str(pawn.get_editor_property("loaded_ammo")) + " vel=" + str(round(vel, 1)) + " vis=" + str(gun.is_visible() if gun else None) + " left=" + str(dist))

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    n = STATE["n"]
    if n == 1:
        pawn.call_method("SelectWeapon", (4,))
        u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
        log("walk")
    if n == 10:
        sample("walk", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftShift true", None)
        log("run")
    if n == 18:
        sample("run", world)
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftShift true", None)
        u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
    if n == 22:
        sample("stop", world)
        # Spend a round so reload has something to do.
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if n == 23:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
    if n == 26:
        sample("fired", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key R true", None)
    if n == 27:
        u.SystemLibrary.execute_console_command(world, "Input.-key R true", None)
    if n == 32:
        sample("reload", world)
    if n == 40:
        sample("reloaded", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key H true", None)
    if n == 41:
        u.SystemLibrary.execute_console_command(world, "Input.-key H true", None)
    if n == 46:
        sample("holster", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key H true", None)
    if n == 47:
        u.SystemLibrary.execute_console_command(world, "Input.-key H true", None)
    if n == 52:
        sample("unholster", world)
    if n >= 54 and STATE["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(STATE["handle"])
        except Exception:
            pass
        STATE["handle"] = None
        log("done")

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
