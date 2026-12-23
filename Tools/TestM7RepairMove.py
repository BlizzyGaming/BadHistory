"""Runtime-test walk, Left Ctrl run, aim speed, and combat actions for every firearm."""
import unreal as u

STATE = {"n": 0, "handle": None, "slot": 1, "phase": 0}

def log(msg):
    u.log("M7RM " + str(msg))

def sample(tag, world):
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    move = pawn.get_editor_property("character_movement")
    vel = pawn.get_velocity().length()
    running = None
    try:
        running = pawn.get_editor_property("bRunning")
    except Exception:
        try:
            running = pawn.get_editor_property("running")
        except Exception as exc:
            running = "fail " + repr(exc)[:60]
    log(tag + " slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " aiming=" + str(pawn.get_editor_property("aiming")) + " reloading=" + str(pawn.get_editor_property("reloading")) + " running=" + str(running) + " max=" + str(round(move.get_editor_property("max_walk_speed"), 1)) + " vel=" + str(round(vel, 1)))

def release_all(world):
    for key in ["W", "LeftControl", "RightMouseButton", "LeftMouseButton", "R", "H"]:
        u.SystemLibrary.execute_console_command(world, "Input.-key " + key + " true", None)

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    n = STATE["n"]
    slot = STATE["slot"]
    if STATE["phase"] == 0:
        if n == 4:
            pawn.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
            pawn.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
        if n == 8:
            sample("idle-unarmed", world)
            u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
        if n == 24:
            sample("walk-unarmed", world)
            u.SystemLibrary.execute_console_command(world, "Input.+key LeftControl true", None)
        if n == 40:
            sample("run-unarmed", world)
            u.SystemLibrary.execute_console_command(world, "Input.-key LeftControl true", None)
        if n == 56:
            sample("walk-after-run-unarmed", world)
            release_all(world)
        if n == 64:
            STATE["phase"] = 1
            STATE["n"] = 0
            STATE["slot"] = 1
        return
    if STATE["phase"] == 1:
        if n == 2:
            pawn.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
            pawn.call_method("SelectWeapon", (slot,))
            log("equip " + str(slot))
        if n == 14:
            sample("idle-armed-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
        if n == 30:
            sample("walk-armed-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key LeftControl true", None)
        if n == 46:
            sample("run-armed-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.-key LeftControl true", None)
        if n == 62:
            sample("walk-after-run-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
        if n == 78:
            sample("aim-walk-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        if n == 90:
            sample("after-aim-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
        if n == 92:
            u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        if n == 100:
            sample("after-fire-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key R true", None)
        if n == 102:
            u.SystemLibrary.execute_console_command(world, "Input.-key R true", None)
        if n == 114:
            sample("reload-walk-" + str(slot), world)
        if n == 130:
            sample("after-reload-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key H true", None)
        if n == 132:
            u.SystemLibrary.execute_console_command(world, "Input.-key H true", None)
        if n == 144:
            sample("holster-walk-" + str(slot), world)
            u.SystemLibrary.execute_console_command(world, "Input.+key H true", None)
        if n == 146:
            u.SystemLibrary.execute_console_command(world, "Input.-key H true", None)
        if n == 158:
            sample("unholster-walk-" + str(slot), world)
            release_all(world)
        if n == 166:
            if slot < 4:
                STATE["slot"] = slot + 1
                STATE["n"] = 0
            else:
                STATE["phase"] = 2
                STATE["n"] = 0
        return
    if STATE["phase"] == 2:
        if n == 4:
            sample("final", world)
            ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
            host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
            peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
            hosts = list(u.GameplayStatics.get_all_actors_of_class(world, host_cls))
            if peds:
                log("ped0 hp=" + str(peds[0].get_editor_property("health")) + " max=" + str(peds[0].get_editor_property("max_health")))
            if hosts:
                log("host0 hp=" + str(hosts[0].get_editor_property("health")) + " max=" + str(hosts[0].get_editor_property("max_health")))
            log("done")
            if STATE["handle"] is not None:
                try:
                    u.unregister_slate_post_tick_callback(STATE["handle"])
                except Exception:
                    pass
                STATE["handle"] = None

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
