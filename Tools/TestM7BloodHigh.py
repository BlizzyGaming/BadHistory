"""Reload the M1911 and fire once at BloodLevel Medium, then High, on living civilians."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None, "level": 2}


def log(msg):
    u.log("M7BH " + str(msg))


def director(w):
    return u.GameplayStatics.get_actor_of_class(w, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))


def pick(w, char):
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
    living.sort(key=lambda p: p.health, reverse=True)
    state["target"] = living[0]
    try:
        state["target"].character_movement.disable_movement()
    except Exception:
        pass


def place(w):
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    origin = char.get_actor_location()
    loc = origin + char.get_actor_forward_vector() * 430.0
    state["target"].set_actor_location(u.Vector(loc.x, loc.y, origin.z), False, True)
    pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["target"].get_actor_location() + u.Vector(0, 0, 42)))


def sample(tag, w):
    char = u.GameplayStatics.get_player_character(w, 0)
    d = director(w)
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    fxs = list(u.GameplayStatics.get_all_actors_of_class(w, fx_cls))
    t = state["target"]
    log(tag + " blood=" + str(d.blood_level) + " ammo=" + str(char.loaded_ammo) + " fx=" + str(len(fxs)) + " " + t.get_name() + " hp=" + str(t.health) + " wounds=" + str(t.wound_count) + " dead=" + str(t.dead))
    for fx in fxs[:4]:
        log(tag + " fx mode=" + str(fx.fx_mode) + " blood=" + str(fx.blood_level) + " life=" + str(fx.life_left))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    d = director(w)
    if state["n"] == 1:
        if char.weapon_slot != 1:
            char.call_method("SelectWeapon", (1,))
        log("start ammo=" + str(char.loaded_ammo) + "/" + str(char.reserve_ammo))
        d.set_editor_property("blood_level", 2)
        pick(w, char)
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
    if state["n"] in (6, 10):
        place(w)
    if state["n"] == 12:
        sample("pre2", w)
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 14:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        sample("hit2", w)
    if state["n"] == 18:
        d.set_editor_property("blood_level", 3)
        pick(w, char)
    if state["n"] in (22, 26):
        place(w)
    if state["n"] == 28:
        sample("pre3", w)
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 30:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        sample("hit3", w)
        d.set_editor_property("blood_level", 2)
        u.SystemLibrary.execute_console_command(w, "Input.-key RightMouseButton true", None)
    if state["n"] >= 34 and state["handle"] is not None:
        log("restored blood=" + str(director(w).blood_level))
        try:
            u.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
        state["handle"] = None
        log("done")


if not world:
    log("no world")
else:
    state["handle"] = u.register_slate_post_tick_callback(tick)
    log("armed")
