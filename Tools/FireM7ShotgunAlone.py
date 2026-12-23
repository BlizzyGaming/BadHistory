"""Place one civilian, aim at the chest, fire the shotgun, and record damage."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None, "other": None}


def log(msg):
    u.log("M7SA " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    char = u.GameplayStatics.get_player_character(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    log(tag + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming))
    log(tag + " actor yaw=" + str(char.get_actor_rotation().yaw) + " cam yaw=" + str(cam.get_camera_rotation().yaw) + " fwd dot cam=" + str(char.get_actor_forward_vector().dot(cam.get_camera_rotation().get_forward_vector())))
    for p in (state["target"], state["other"]):
        if p:
            log(tag + " " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(p.wound_count) + " loc=" + str(p.get_actor_location()))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    if state["n"] == 1:
        if char.weapon_slot != 3:
            char.call_method("SelectWeapon", (3,))
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        state["target"] = living[0]
        state["other"] = living[1]
        for p in (state["target"], state["other"]):
            try:
                p.character_movement.disable_movement()
            except Exception:
                pass
        # Keep the second civilian far to the side so a legitimate aimed blast should miss them.
        side = char.get_actor_location() + char.get_actor_right_vector() * 700.0
        state["other"].set_actor_location(u.Vector(side.x, side.y, char.get_actor_location().z), False, True)
    if state["n"] in (6, 12, 18):
        cam_loc = cam.get_camera_location()
        fwd = cam.get_camera_rotation().get_forward_vector()
        chest = cam_loc + fwd * 420.0
        state["target"].set_actor_location(u.Vector(chest.x, chest.y, char.get_actor_location().z), False, True)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["target"].get_actor_location() + u.Vector(0, 0, 42)))
    if state["n"] == 22:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 24:
        sample("hit")
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_ShotgunAlone.png")
    if state["n"] >= 28 and state["handle"] is not None:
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
