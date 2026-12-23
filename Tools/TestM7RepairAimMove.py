"""Retest aim, fire, reload, switch, and holster while W is held."""
import unreal as u

STATE = {"n": 0, "handle": None, "slot": 1}

def log(msg):
    u.log("M7RA " + str(msg))

def sample(tag, world):
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    move = pawn.get_editor_property("character_movement")
    log(tag + " slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " aiming=" + str(pawn.get_editor_property("aiming")) + " reloading=" + str(pawn.get_editor_property("reloading")) + " running=" + str(pawn.get_editor_property("bRunning")) + " max=" + str(round(move.get_editor_property("max_walk_speed"), 1)) + " vel=" + str(round(pawn.get_velocity().length(), 1)) + " ammo=" + str(pawn.get_editor_property("loaded_ammo")))

def hold_w(world):
    u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    n = STATE["n"]
    slot = STATE["slot"]
    if n == 2:
        pawn.set_actor_location(u.Vector(-1400.0, -2800.0, 120.0), False, True)
        pawn.set_actor_rotation(u.Rotator(0.0, 0.0, 90.0), False)
        pawn.call_method("SelectWeapon", (slot,))
        hold_w(world)
        log("start " + str(slot))
    if n == 16:
        sample("walk-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
        hold_w(world)
    if n == 30:
        sample("aim-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        hold_w(world)
    if n == 42:
        sample("after-aim-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
        hold_w(world)
    if n == 44:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        hold_w(world)
    if n == 52:
        sample("fire-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key R true", None)
        hold_w(world)
    if n == 54:
        u.SystemLibrary.execute_console_command(world, "Input.-key R true", None)
        hold_w(world)
    if n == 64:
        sample("reload-" + str(slot), world)
        hold_w(world)
    if n == 78:
        sample("after-reload-" + str(slot), world)
        nxt = 1 if slot == 4 else slot + 1
        pawn.call_method("SelectWeapon", (nxt,))
        hold_w(world)
    if n == 90:
        sample("switch-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key H true", None)
        hold_w(world)
    if n == 92:
        u.SystemLibrary.execute_console_command(world, "Input.-key H true", None)
        hold_w(world)
    if n == 102:
        sample("holster-" + str(slot), world)
        u.SystemLibrary.execute_console_command(world, "Input.-key W true", None)
    if n == 108:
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
