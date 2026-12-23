"""Place a civilian, fire, and sample living CombatShot traces."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None}


def log(msg):
    u.log("M7FS2 " + str(msg))


def sample(tag):
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    char = u.GameplayStatics.get_player_character(w, 0)
    gun = char.gun_mesh
    log(tag + " muzzle=" + str(gun.get_socket_location("Muzzle") if gun else None) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming))
    cam = u.GameplayStatics.get_player_camera_manager(w, 0)
    log(tag + " cam=" + str(cam.get_camera_location()) + " rot=" + str(cam.get_camera_rotation()))
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    shots = list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls))
    log(tag + " shots=" + str(len(shots)))
    for s in shots[:8]:
        log(tag + " " + s.get_name() + " loc=" + str(s.get_actor_location()) + " end=" + str(s.trace_end) + " impact=" + str(s.impact_point) + " range=" + str(s.shot_range) + " dmg=" + str(s.shot_damage) + " life=" + str(s.life_left))
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls):
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        if dist < 700.0:
            log(tag + " " + p.get_name() + " hp=" + str(p.health) + " wounds=" + str(p.wound_count))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    if state["n"] == 1:
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        origin = char.get_actor_location()
        fwd = char.get_actor_forward_vector()
        loc = u.Vector(origin.x + fwd.x * 420.0, origin.y + fwd.y * 420.0, origin.z)
        target = living[0]
        try:
            target.character_movement.disable_movement()
        except Exception:
            pass
        target.set_actor_location(loc, False, True)
        chest = loc + u.Vector(0, 0, 42)
        cam = u.GameplayStatics.get_player_camera_manager(w, 0)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest))
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
        log("placed " + target.get_name() + " " + str(target.get_actor_location()))
    if state["n"] == 12:
        sample("pre")
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
        log("fired")
    if state["n"] == 16:
        sample("live")
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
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
