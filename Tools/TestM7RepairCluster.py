"""Aim at one civilian beside another and confirm only the hit actor loses health."""
import unreal as u

STATE = {"n": 0, "handle": None, "a": None, "b": None, "slot": 1}

def log(msg):
    u.log("M7RC " + str(msg))

def living_peds(world):
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    return [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.get_editor_property("dead")]

def sample(tag, world):
    char = u.GameplayStatics.get_player_character(world, 0)
    log(tag + " slot=" + str(char.get_editor_property("weapon_slot")) + " ammo=" + str(char.get_editor_property("loaded_ammo")))
    for p in (STATE["a"], STATE["b"]):
        if p:
            log(tag + " " + p.get_name() + " hp=" + str(p.get_editor_property("health")) + " dead=" + str(p.get_editor_property("dead")) + " wounds=" + str(p.get_editor_property("wound_count")))

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    n = STATE["n"]
    if n == 1:
        u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        char.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
        char.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
        char.call_method("SelectWeapon", (STATE["slot"],))
    if n == 8:
        u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
        living = living_peds(world)
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        if len(living) < 2:
            log("need two living peds have=" + str(len(living)))
        else:
            STATE["a"] = living[0]
            STATE["b"] = living[1]
            for p in (STATE["a"], STATE["b"]):
                try:
                    p.character_movement.disable_movement()
                except Exception:
                    pass
    if n in (10, 14, 18) and STATE["a"] and STATE["b"]:
        cam_loc = cam.get_camera_location()
        fwd = cam.get_camera_rotation().get_forward_vector()
        right = cam.get_camera_rotation().get_right_vector()
        chest = cam_loc + fwd * 520.0
        z = char.get_actor_location().z
        STATE["a"].set_actor_location(u.Vector(chest.x - right.x * 90.0, chest.y - right.y * 90.0, z), False, True)
        STATE["b"].set_actor_location(u.Vector(chest.x + right.x * 90.0, chest.y + right.y * 90.0, z), False, True)
        look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), STATE["a"].get_actor_location() + u.Vector(0, 0, 42))
        pc.set_control_rotation(look)
    if n == 20:
        sample("pre", world)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if n == 22:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        sample("hit", world)
    if n >= 26:
        sample("after", world)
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
