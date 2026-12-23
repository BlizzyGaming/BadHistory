"""Diagnose shotgun aim: release/repress aim, place a target ahead, trace, then fire."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None}


def log(msg):
    u.log("M7SD " + str(msg))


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
        if char.weapon_slot != 3:
            char.call_method("SelectWeapon", (3,))
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        state["target"] = living[0]
        try:
            state["target"].character_movement.disable_movement()
        except Exception:
            pass
        log("player=" + str(char.get_actor_location()) + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo))
    if state["n"] == 3:
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
    if state["n"] in (8, 14, 20):
        origin = char.get_actor_location()
        fwd = char.get_actor_forward_vector()
        loc = origin + fwd * 450.0
        state["target"].set_actor_location(u.Vector(loc.x, loc.y, origin.z), False, True)
        chest = state["target"].get_actor_location() + u.Vector(0, 0, 42)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest))
    if state["n"] == 22:
        gun = char.gun_mesh
        muzzle = gun.get_socket_location("Muzzle")
        chest = state["target"].get_actor_location() + u.Vector(0, 0, 42)
        cam_loc = cam.get_camera_location()
        cam_fwd = cam.get_camera_rotation().get_forward_vector()
        cam_end = cam_loc + cam_fwd * 1800.0
        cam_hit = u.SystemLibrary.line_trace_single(w, cam_loc, cam_end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
        muz_hit = u.SystemLibrary.line_trace_single(w, muzzle, chest, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
        log("pre aiming=" + str(char.aiming) + " ammo=" + str(char.loaded_ammo) + " player=" + str(char.get_actor_location()))
        log("pre cam=" + str(cam_loc) + " camrot=" + str(cam.get_camera_rotation()) + " actorrot=" + str(char.get_actor_rotation()))
        log("pre muzzle=" + str(muzzle) + " target=" + str(state["target"].get_name()) + " loc=" + str(state["target"].get_actor_location()) + " hp=" + str(state["target"].health))
        log("pre cam hit=" + str(cam_hit))
        log("pre muz hit=" + str(muz_hit))
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 24:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        log("hit ammo=" + str(char.loaded_ammo) + " " + state["target"].get_name() + " hp=" + str(state["target"].health) + " wounds=" + str(state["target"].wound_count) + " dead=" + str(state["target"].dead))
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_ShotgunDiag.png")
    if state["n"] >= 28 and state["handle"] is not None:
        log("after ammo=" + str(char.loaded_ammo) + " hp=" + str(state["target"].health) + " wounds=" + str(state["target"].wound_count))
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
