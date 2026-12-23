"""Finish the wounded civilian, then sample fall and ragdoll settle."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None}


def log(msg):
    u.log("M7KS " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    t = state["target"]
    if not t:
        return
    mesh = t.mesh
    pelvis = mesh.get_socket_location("pelvis") if mesh else t.get_actor_location()
    vel = mesh.get_physics_linear_velocity("pelvis") if mesh else u.Vector(0, 0, 0)
    log(tag + " " + t.get_name() + " hp=" + str(t.health) + " dead=" + str(t.dead) + " ragdoll=" + str(t.ragdoll) + " wounds=" + str(t.wound_count) + " pelvis=" + str(pelvis) + " speed=" + str(vel.length()))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    if state["n"] == 1:
        if char.weapon_slot != 1:
            char.call_method("SelectWeapon", (1,))
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        wounded = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if (not p.dead) and p.health < 60.0]
        if not wounded:
            wounded = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        wounded.sort(key=lambda p: p.health)
        state["target"] = wounded[0]
        try:
            state["target"].character_movement.disable_movement()
        except Exception:
            pass
        log("target " + state["target"].get_name() + " hp=" + str(state["target"].health))
    if state["n"] in (4, 8, 12) and state["target"] and not state["target"].dead:
        cam_loc = cam.get_camera_location()
        fwd = cam.get_camera_rotation().get_forward_vector()
        chest = cam_loc + fwd * 400.0
        state["target"].set_actor_location(u.Vector(chest.x, chest.y, char.get_actor_location().z), False, True)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["target"].get_actor_location() + u.Vector(0, 0, 42)))
    if state["n"] == 14:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 16:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        sample("hit")
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_DeathFall.png")
    if state["n"] in (22, 30, 40):
        sample("settle" + str(state["n"]))
    if state["n"] == 40:
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_DeathSettle.png")
    if state["n"] >= 42 and state["handle"] is not None:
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
