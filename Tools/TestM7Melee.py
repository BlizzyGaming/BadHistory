"""Punch a nearby civilian and confirm melee damage plus independent nearby health."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "target": None, "other": None}


def log(msg):
    u.log("M7ML " + str(msg))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    if state["n"] == 1:
        u.SystemLibrary.execute_console_command(w, "Input.-key RightMouseButton true", None)
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        char.call_method("SelectWeapon", (0,))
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
    if state["n"] in (6, 10, 14):
        origin = char.get_actor_location()
        fwd = char.get_actor_forward_vector()
        right = char.get_actor_right_vector()
        state["target"].set_actor_location(origin + fwd * 110.0, False, True)
        state["other"].set_actor_location(origin + right * 400.0, False, True)
        pc.set_control_rotation(char.get_actor_rotation())
    if state["n"] == 16:
        log("pre " + state["target"].get_name() + " hp=" + str(state["target"].health) + " other " + state["other"].get_name() + " hp=" + str(state["other"].health) + " slot=" + str(char.weapon_slot))
        u.SystemLibrary.execute_console_command(w, "Input.+key LeftMouseButton true", None)
    if state["n"] == 18:
        u.SystemLibrary.execute_console_command(w, "Input.-key LeftMouseButton true", None)
        log("hit " + state["target"].get_name() + " hp=" + str(state["target"].health) + " wounds=" + str(state["target"].wound_count) + " other hp=" + str(state["other"].health))
    if state["n"] == 20:
        u.SystemLibrary.execute_console_command(w, "Input.+key RightMouseButton true", None)
    if state["n"] == 24:
        log("block blocking=" + str(char.blocking) + " slot=" + str(char.weapon_slot))
        u.SystemLibrary.execute_console_command(w, "Input.-key RightMouseButton true", None)
    if state["n"] >= 28 and state["handle"] is not None:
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
