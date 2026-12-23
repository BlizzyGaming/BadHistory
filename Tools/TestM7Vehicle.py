"""Stand beside the nearest Silverline and try enter then exit."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "car": None}


def log(msg):
    u.log("M7VH " + str(msg))


def tick(_dt):
    state["n"] += 1
    w = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not w:
        return
    char = u.GameplayStatics.get_player_character(w, 0)
    pc = u.GameplayStatics.get_player_controller(w, 0)
    if state["n"] == 1:
        u.SystemLibrary.execute_console_command(w, "Input.-key E true", None)
        u.SystemLibrary.execute_console_command(w, "Input.-key F true", None)
        car_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
        cars = list(u.GameplayStatics.get_all_actors_of_class(w, car_cls))
        cars.sort(key=lambda c: (c.get_actor_location() - char.get_actor_location()).length())
        state["car"] = cars[0]
        log("car=" + state["car"].get_name() + " dist=" + str((state["car"].get_actor_location() - char.get_actor_location()).length()))
    if state["n"] in (4, 8, 12) and state["car"]:
        loc = state["car"].get_actor_location()
        right = state["car"].get_actor_right_vector()
        # Driver door is on the negative right side of the Silverline.
        char.set_actor_location(u.Vector(loc.x - right.x * 145.0, loc.y - right.y * 145.0, loc.z + 90.0), False, True)
        log("placed dist=" + str((state["car"].get_actor_location() - char.get_actor_location()).length()) + " player=" + str(char.get_actor_location()))
    if state["n"] == 16:
        u.SystemLibrary.execute_console_command(w, "Input.+key F true", None)
    if state["n"] == 18:
        u.SystemLibrary.execute_console_command(w, "Input.-key F true", None)
    if state["n"] == 26:
        pawn = pc.get_controlled_pawn()
        log("after enter pawn=" + str(pawn.get_name() if pawn else None) + " class=" + str(pawn.get_class().get_name() if pawn else None))
        try:
            log("car driver=" + str(state["car"].get_editor_property("driver")))
        except Exception as exc:
            log("driver fail " + repr(exc)[:80])
        u.SystemLibrary.execute_console_command(w, "Input.+key F true", None)
    if state["n"] == 28:
        u.SystemLibrary.execute_console_command(w, "Input.-key F true", None)
    if state["n"] == 36:
        pawn = pc.get_controlled_pawn()
        log("after exit pawn=" + str(pawn.get_name() if pawn else None) + " class=" + str(pawn.get_class().get_name() if pawn else None))
    if state["n"] >= 38 and state["handle"] is not None:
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
