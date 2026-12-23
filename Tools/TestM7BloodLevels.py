"""Fire one M1911 shot at each BloodLevel and record whether blood FX spawned."""
import unreal as u

STATE = {"n": 0, "handle": None, "level": 0, "target": None, "pre_hp": None}

def log(msg):
    u.log("M7BV " + str(msg))

def director(world):
    return u.GameplayStatics.get_actor_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))

def sample(tag, world):
    char = u.GameplayStatics.get_player_character(world, 0)
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    fxs = list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls))
    d = director(world)
    log(tag + " blood=" + str(d.blood_level if d else None) + " ammo=" + str(char.loaded_ammo) + " fx=" + str(len(fxs)))
    for fx in fxs[:6]:
        log(tag + " fx mode=" + str(fx.fx_mode) + " blood=" + str(fx.blood_level) + " life=" + str(fx.life_left) + " loc=" + str(fx.get_actor_location()))
    if STATE["target"]:
        t = STATE["target"]
        log(tag + " " + t.get_name() + " hp=" + str(t.health) + " wounds=" + str(t.wound_count) + " dead=" + str(t.dead))

def place(world):
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    if STATE["target"] is None:
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        STATE["target"] = living[0]
        try:
            STATE["target"].character_movement.disable_movement()
        except Exception:
            pass
    cam_loc = cam.get_camera_location()
    fwd = cam.get_camera_rotation().get_forward_vector()
    chest = cam_loc + fwd * 460.0
    STATE["target"].set_actor_location(u.Vector(chest.x, chest.y, char.get_actor_location().z), False, True)
    pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), STATE["target"].get_actor_location() + u.Vector(0, 0, 42)))

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    char = u.GameplayStatics.get_player_character(world, 0)
    d = director(world)
    # Levels 0,1,2,3. Each cycle is 16 ticks.
    cycle = (STATE["n"] - 1) // 16
    step = (STATE["n"] - 1) % 16
    if cycle > 3:
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None
        if d:
            d.set_editor_property("blood_level", 2)
        u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        log("restored blood=2")
        log("done")
        return
    if step == 0:
        STATE["level"] = cycle
        if d:
            d.set_editor_property("blood_level", cycle)
        if char.get_editor_property("weapon_slot") != 1:
            char.call_method("SelectWeapon", (1,))
        u.SystemLibrary.execute_console_command(world, "Input.-key RightMouseButton true", None)
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        u.SystemLibrary.execute_console_command(world, "Input.+key RightMouseButton true", None)
        log("level " + str(cycle))
    if step in (3, 7, 10):
        place(world)
    if step == 12:
        sample("pre" + str(cycle), world)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    if step == 13:
        sample("hit" + str(cycle), world)
    if step == 14:
        u.SystemLibrary.execute_console_command(world, "Input.-key LeftMouseButton true", None)
        sample("after" + str(cycle), world)

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
