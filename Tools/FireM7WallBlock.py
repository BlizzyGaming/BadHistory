"""Aim at a solid wall with a civilian behind the look line and confirm the wall stops the shot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None, "wall": None}


def log(msg):
    u.log("M7WB " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    char = u.GameplayStatics.get_player_character(w, 0)
    log(tag + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo))
    if state["target"]:
        t = state["target"]
        log(tag + " " + t.get_name() + " hp=" + str(t.health) + " dead=" + str(t.dead) + " wounds=" + str(t.wound_count))
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    shots = list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls))
    log(tag + " shots=" + str(len(shots)))
    for s in shots[:2]:
        log(tag + " impact=" + str(s.impact_point) + " dmg=" + str(s.shot_damage))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    if state["n"] == 1:
        u.SystemLibrary.execute_console_command(w, "Input.-key RightMouseButton true", None)
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        if char.weapon_slot != 2:
            char.call_method("SelectWeapon", (2,))
    if state["n"] == 3:
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        start = char.get_actor_location() + u.Vector(0, 0, 60)
        # Sweep a few yaws to find a nearby wall.
        found = None
        for yaw in range(0, 360, 15):
            rot = u.Rotator(0.0, 0.0, float(yaw))
            end = start + rot.get_forward_vector() * 1800.0
            hit = u.SystemLibrary.line_trace_single(w, start, end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
            if hit:
                actor = hit.to_tuple()[9] if hasattr(hit, "to_tuple") else None
                loc = hit.to_tuple()[4]
                dist = (loc - start).length()
                name = actor.get_name() if actor else "world"
                if dist > 180.0 and "Pedestrian" not in name and "Hostile" not in name and "Traffic" not in name and "Silverline" not in name:
                    found = (yaw, loc, dist, name)
                    break
        if not found:
            log("no wall")
        else:
            state["wall"] = found
            log("wall yaw=" + str(found[0]) + " dist=" + str(found[2]) + " actor=" + str(found[3]) + " loc=" + str(found[1]))
            ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
            living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
            living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
            state["target"] = living[0]
            try:
                state["target"].character_movement.disable_movement()
            except Exception:
                pass
    if state["n"] in (4, 8, 12) and state["wall"] and state["target"]:
        yaw, loc, dist, name = state["wall"]
        rot = u.Rotator(0.0, 0.0, float(yaw))
        behind = loc + rot.get_forward_vector() * 160.0
        state["target"].set_actor_location(u.Vector(behind.x, behind.y, char.get_actor_location().z), False, True)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), loc))
    if state["n"] == 14:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
        log("fired")
    if state["n"] == 16:
        sample("hit")
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
    if state["n"] >= 20 and state["handle"] is not None:
        sample("after")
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
