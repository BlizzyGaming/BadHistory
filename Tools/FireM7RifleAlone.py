"""Aim the rifle at one civilian and confirm only that actor is damaged."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None, "other": None}


def log(msg):
    u.log("M7RA " + str(msg))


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
        char.call_method("SelectWeapon", (4,))
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: p.health, reverse=True)
        state["target"] = living[0]
        state["other"] = living[1]
        for p in (state["target"], state["other"]):
            try:
                p.character_movement.disable_movement()
            except Exception:
                pass
        side = char.get_actor_location() + char.get_actor_right_vector() * 650.0
        state["other"].set_actor_location(u.Vector(side.x, side.y, char.get_actor_location().z), False, True)
    if state["n"] == 4:
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
    if state["n"] in (10, 16, 22):
        origin = char.get_actor_location()
        loc = origin + char.get_actor_forward_vector() * 500.0
        state["target"].set_actor_location(u.Vector(loc.x, loc.y, origin.z), False, True)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), state["target"].get_actor_location() + u.Vector(0, 0, 42)))
    if state["n"] == 24:
        log("pre slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming) + " " + state["target"].get_name() + " hp=" + str(state["target"].health) + " other " + state["other"].get_name() + " hp=" + str(state["other"].health))
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 26:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        log("hit ammo=" + str(char.loaded_ammo) + " " + state["target"].get_name() + " hp=" + str(state["target"].health) + " wounds=" + str(state["target"].wound_count) + " other hp=" + str(state["other"].health) + " other wounds=" + str(state["other"].wound_count))
        fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
        shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
        log("fx=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(w, fx_cls)))) + " shots=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(w, shot_cls)))))
    if state["n"] >= 30 and state["handle"] is not None:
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
