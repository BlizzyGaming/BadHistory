"""Fire the rifle at a remaining hostile and record hits to defeat."""
import unreal as u

STATE = {"n": 0, "handle": None, "target": None, "start": 0.0, "shots": 0}

def log(msg):
    u.log("M7RHST " + str(msg))

def living_host(world):
    host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
    living = [p for p in u.GameplayStatics.get_all_actors_of_class(world, host_cls) if not p.get_editor_property("dead")]
    log("living hosts=" + str(len(living)))
    return living[0] if living else None

def place_and_aim(world, target):
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    origin = char.get_actor_location()
    fwd = char.get_actor_forward_vector()
    loc = u.Vector(origin.x + fwd.x * 420.0, origin.y + fwd.y * 420.0, origin.z)
    try:
        target.character_movement.disable_movement()
    except Exception:
        pass
    target.set_actor_location(loc, False, True)
    chest = u.Vector(loc.x, loc.y, loc.z + 42.0)
    pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest))

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    char = u.GameplayStatics.get_player_character(world, 0)
    n = STATE["n"]
    if n == 2:
        char.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
        char.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
        char.call_method("SelectWeapon", (4,))
        log("equip rifle dmg=" + str(char.get_editor_property("weapon_damage")) + " ammo=" + str(char.get_editor_property("loaded_ammo")))
    if n == 10:
        STATE["target"] = living_host(world)
        if STATE["target"]:
            STATE["start"] = STATE["target"].get_editor_property("health")
            place_and_aim(world, STATE["target"])
            u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
            log("aim " + STATE["target"].get_name() + " hp=" + str(STATE["start"]))
        else:
            log("no living hostile")
    if n in (14, 16) and STATE["target"]:
        place_and_aim(world, STATE["target"])
    if n == 18 and STATE["target"]:
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if n == 20 and STATE["target"]:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        STATE["shots"] += 1
    if n == 24 and STATE["target"]:
        hp = STATE["target"].get_editor_property("health")
        dead = STATE["target"].get_editor_property("dead")
        log("hit" + str(STATE["shots"]) + " start=" + str(STATE["start"]) + " applied=" + str(STATE["start"] - hp) + " remain=" + str(hp) + " dead=" + str(dead))
        STATE["start"] = hp
        if (not dead) and STATE["shots"] < 4:
            STATE["n"] = 13
            return
        if dead:
            log("defeated hits=" + str(STATE["shots"]))
    if n >= 28 or (n >= 12 and not STATE["target"] and n != 10):
        u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None
        log("done")

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
