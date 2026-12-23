"""Fire past a civilian into empty space and confirm no health loss."""
import unreal as u

STATE = {"n": 0, "handle": None, "target": None}

def log(msg):
    u.log("M7RMiss " + str(msg))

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
        if char.get_editor_property("weapon_slot") != 1 or char.get_editor_property("holstered"):
            char.call_method("SelectWeapon", (1,))
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.get_editor_property("dead")]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        STATE["target"] = living[0] if living else None
        if STATE["target"]:
            try:
                STATE["target"].character_movement.disable_movement()
            except Exception:
                pass
    if n == 6:
        u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
    if n in (8, 12) and STATE["target"]:
        origin = char.get_actor_location()
        STATE["target"].set_actor_location(u.Vector(origin.x + 420.0, origin.y + 180.0, origin.z), False, True)
        miss = u.Vector(origin.x + 700.0, origin.y - 220.0, origin.z + 42.0)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), miss))
    if n == 14 and STATE["target"]:
        log("pre " + STATE["target"].get_name() + " hp=" + str(STATE["target"].get_editor_property("health")) + " ammo=" + str(char.get_editor_property("loaded_ammo")))
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if n == 16:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        if STATE["target"]:
            log("after " + STATE["target"].get_name() + " hp=" + str(STATE["target"].get_editor_property("health")) + " dead=" + str(STATE["target"].get_editor_property("dead")) + " ammo=" + str(char.get_editor_property("loaded_ammo")))
    if n >= 20:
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
