"""Aim the camera at a civilian on the look ray, then fire and sample damage."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None}


def log(msg):
    u.log("M7AS " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    char = u.GameplayStatics.get_player_character(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    log(tag + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming) + " cam=" + str(cam.get_camera_location()) + " rot=" + str(cam.get_camera_rotation()))
    target = state["target"]
    if target:
        log(tag + " " + target.get_name() + " hp=" + str(target.health) + " dead=" + str(target.dead) + " wounds=" + str(target.wound_count) + " loc=" + str(target.get_actor_location()))
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    shots = list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls))
    log(tag + " shots=" + str(len(shots)))
    for s in shots[:3]:
        log(tag + " shot end=" + str(s.trace_end) + " impact=" + str(s.impact_point) + " dmg=" + str(s.shot_damage))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    if state["n"] == 1:
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        state["target"] = living[0]
        try:
            state["target"].character_movement.disable_movement()
        except Exception:
            pass
    if state["n"] in (4, 8, 12):
        cam_loc = cam.get_camera_location()
        fwd = cam.get_camera_rotation().get_forward_vector()
        # Keep the civilian on the current camera ray at chest height.
        chest = cam_loc + fwd * 520.0
        loc = u.Vector(chest.x, chest.y, char.get_actor_location().z)
        state["target"].set_actor_location(loc, False, True)
        look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["target"].get_actor_location() + u.Vector(0, 0, 42))
        pc.set_control_rotation(look)
        log("aim " + str(state["n"]) + " target=" + str(state["target"].get_actor_location()) + " look=" + str(look))
    if state["n"] == 14:
        cam_loc = cam.get_camera_location()
        end = cam_loc + cam.get_camera_rotation().get_forward_vector() * 1800.0
        hit = u.SystemLibrary.line_trace_single(w, cam_loc, end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
        if hit:
            t = hit.to_tuple()
            log("camhit " + str(t[9]) + " " + str(t[4]))
        else:
            log("camhit none")
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
        log("fired")
    if state["n"] == 18:
        sample("live")
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
    if state["n"] >= 22 and state["handle"] is not None:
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
