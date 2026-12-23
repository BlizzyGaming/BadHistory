"""Fire, reload, switch, and holster while walking in open space."""
import unreal as u

STATE = {"n": 0, "handle": None, "slot": 1}

def log(msg):
    u.log("M7RF " + str(msg))

def sample(tag, world):
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    move = pawn.get_editor_property("character_movement")
    loc = pawn.get_actor_location()
    wdown = False
    try:
        wdown = pc.is_input_key_down(u.Key("W"))
    except Exception as exc:
        wdown = "err:" + str(exc)
    log(tag + " slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " aiming=" + str(pawn.get_editor_property("aiming")) + " reloading=" + str(pawn.get_editor_property("reloading")) + " running=" + str(pawn.get_editor_property("bRunning")) + " max=" + str(round(move.get_editor_property("max_walk_speed"), 1)) + " vel=" + str(round(pawn.get_velocity().length(), 1)) + " w=" + str(wdown) + " loc=" + str(round(loc.x, 1)) + "," + str(round(loc.y, 1)) + " ammo=" + str(pawn.get_editor_property("loaded_ammo")))

def hold_w(world):
    u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)

def reset_open(world, slot):
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pawn.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
    pawn.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
    pawn.call_method("SelectWeapon", (slot,))
    hold_w(world)

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    n = STATE["n"]
    slot = STATE["slot"]
    if n == 2:
        reset_open(world, slot)
        log("start " + str(slot))
    if n == 14:
        sample("walk-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
        hold_w(world)
    if n == 16:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        hold_w(world)
    if n == 22:
        sample("fire-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key R true", None)
        hold_w(world)
    if n == 24:
        u.SystemLibrary.execute_console_command(world, "Input.-key R true", None)
        hold_w(world)
    if n == 32:
        sample("reload-" + str(slot), world)
        hold_w(world)
    if n == 40:
        sample("after-reload-" + str(slot), world)
        nxt = 1 if slot == 4 else slot + 1
        u.GameplayStatics.get_player_pawn(world, 0).call_method("SelectWeapon", (nxt,))
        hold_w(world)
    if n == 48:
        sample("switch-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key H true", None)
        hold_w(world)
    if n == 50:
        u.SystemLibrary.execute_console_command(world, "Input.-key H true", None)
        hold_w(world)
    if n == 56:
        sample("holster-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
    if n == 60:
        if slot < 4:
            STATE["slot"] = slot + 1
            STATE["n"] = 0
        else:
            log("done")
            if STATE["handle"] is not None:
                try:
                    u.unregister_slate_post_tick_callback(STATE["handle"])
                except Exception:
                    pass
                STATE["handle"] = None

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
