"""Aim at the placed civilian, fire once, and sample shots on the next ticks."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "fired": False}


def log(msg):
    u.log("M7FT " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        log(tag + " no world")
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shots = list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls))
    fxs = list(u.GameplayStatics.get_all_actors_of_class(w, fx_cls))
    log(tag + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming) + " shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
    for s in shots[:8]:
        log(tag + " shot loc=" + str(s.get_actor_location()) + " range=" + str(s.shot_range) + " dmg=" + str(s.shot_damage) + " impact=" + str(s.impact_point) + " life=" + str(s.life_left) + " fwd=" + str(s.get_actor_forward_vector()))
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls):
        if p.get_name() in ("BP_Pedestrian_C_0", "BP_Pedestrian_C_1"):
            log(tag + " " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(p.wound_count) + " last=" + str(p.last_damage_time))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    target = None
    for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls):
        if p.get_name() == "BP_Pedestrian_C_1" and not p.dead:
            target = p
            break
    if state["n"] == 1 and target:
        origin = char.get_actor_location()
        fwd = char.get_actor_forward_vector()
        loc = u.Vector(origin.x + fwd.x * 360.0, origin.y + fwd.y * 360.0, origin.z)
        try:
            target.character_movement.disable_movement()
        except Exception:
            pass
        target.set_actor_location(loc, False, True)
        chest = u.Vector(loc.x, loc.y, loc.z + 42.0)
        cam = u.GameplayStatics.get_player_camera_manager(w, 0)
        look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest)
        pc.set_control_rotation(look)
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        log("placed " + str(target.get_actor_location()) + " hp=" + str(target.health))
    if state["n"] == 12:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
        state["fired"] = True
        log("fired")
    if state["n"] == 13:
        sample("t13")
    if state["n"] == 14:
        sample("t14")
    if state["n"] == 16:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        sample("t16")
    if state["n"] >= 20 and state["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(state["handle"])
        except Exception:
            pass
        log("done")


if not world:
    log("no world")
else:
    state["handle"] = u.register_slate_post_tick_callback(tick)
    log("armed")
