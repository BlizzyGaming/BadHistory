"""Fire each firearm at one civilian and one hostile and record damage."""
import unreal as u

STATE = {"n": 0, "handle": None, "slot": 1, "target": None, "kind": "ped", "start": 0.0, "shots": 0}

def log(msg):
    u.log("M7RD " + str(msg))

def living_ped(world):
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    living = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.get_editor_property("dead")]
    full = [p for p in living if p.get_editor_property("health") >= 39.0]
    return (full or living or [None])[0]

def living_host(world):
    host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
    living = [p for p in u.GameplayStatics.get_all_actors_of_class(world, host_cls) if not p.get_editor_property("dead")]
    full = [p for p in living if p.get_editor_property("health") >= 43.0]
    return (full or living or [None])[0]

def place_and_aim(world, target, dist):
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    origin = char.get_actor_location()
    fwd = char.get_actor_forward_vector()
    loc = u.Vector(origin.x + fwd.x * dist, origin.y + fwd.y * dist, origin.z)
    try:
        target.character_movement.disable_movement()
    except Exception:
        pass
    target.set_actor_location(loc, False, True)
    chest = u.Vector(loc.x, loc.y, loc.z + 42.0)
    look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest)
    pc.set_control_rotation(look)

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    char = u.GameplayStatics.get_player_character(world, 0)
    n = STATE["n"]
    slot = STATE["slot"]
    if n == 2:
        char.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
        char.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
        char.call_method("SelectWeapon", (slot,))
        STATE["kind"] = "ped"
        STATE["shots"] = 0
        log("equip " + str(slot) + " dmg=" + str(char.get_editor_property("weapon_damage")))
    if n == 12:
        target = living_ped(world) if STATE["kind"] == "ped" else living_host(world)
        STATE["target"] = target
        if not target:
            log("missing " + STATE["kind"])
        else:
            STATE["start"] = target.get_editor_property("health")
            dist = 280.0 if slot == 3 else 420.0
            place_and_aim(world, target, dist)
            u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
            log("aim " + STATE["kind"] + " " + target.get_name() + " hp=" + str(STATE["start"]))
    if n in (16, 18):
        if STATE["target"]:
            dist = 280.0 if slot == 3 else 420.0
            place_and_aim(world, STATE["target"], dist)
    if n == 20:
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if n == 22:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        STATE["shots"] += 1
    if n == 26:
        t = STATE["target"]
        if t:
            hp = t.get_editor_property("health")
            dead = t.get_editor_property("dead")
            applied = STATE["start"] - hp
            log("hit" + str(STATE["shots"]) + " " + STATE["kind"] + " slot=" + str(slot) + " start=" + str(STATE["start"]) + " applied=" + str(applied) + " remain=" + str(hp) + " dead=" + str(dead))
            STATE["start"] = hp
            if (not dead) and STATE["shots"] < 4:
                STATE["n"] = 15
                return
            if dead:
                log("defeated " + STATE["kind"] + " slot=" + str(slot) + " hits=" + str(STATE["shots"]))
        u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        if STATE["kind"] == "ped":
            STATE["kind"] = "host"
            STATE["shots"] = 0
            STATE["n"] = 10
            return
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
