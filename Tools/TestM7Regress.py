"""Short regression: talk prompt path and Silverline enter/exit."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
state = {"n": 0, "handle": None, "car": None, "ped": None}


def log(msg):
    u.log("M7RG " + str(msg))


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
        u.SystemLibrary.execute_console_command(w, "Input.-key W true", None)
        ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
        living = [p for p in u.GameplayStatics.get_all_actors_of_class(w, ped_cls) if not p.dead]
        living.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        state["ped"] = living[0]
        car_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
        cars = list(u.GameplayStatics.get_all_actors_of_class(w, car_cls))
        cars.sort(key=lambda c: (c.get_actor_location() - char.get_actor_location()).length())
        state["car"] = cars[0] if cars else None
        log("start ped=" + str(state["ped"].get_name() if state["ped"] else None) + " car=" + str(state["car"].get_name() if state["car"] else None) + " pawn=" + str(pc.get_controlled_pawn().get_name() if pc.get_controlled_pawn() else None))
    if state["n"] in (4, 8) and state["ped"]:
        loc = state["ped"].get_actor_location()
        char.set_actor_location(u.Vector(loc.x + 80.0, loc.y, char.get_actor_location().z), False, True)
    if state["n"] == 10:
        u.SystemLibrary.execute_console_command(w, "Input.+key E true", None)
    if state["n"] == 12:
        u.SystemLibrary.execute_console_command(w, "Input.-key E true", None)
        talking = None
        for prop in ["talking", "in_conversation", "conversation"]:
            try:
                talking = state["ped"].get_editor_property(prop)
                break
            except Exception:
                pass
        log("talk prop=" + str(talking) + " ped_speed=" + str(state["ped"].get_velocity().length()))
    if state["n"] == 16 and state["car"]:
        loc = state["car"].get_actor_location()
        char.set_actor_location(u.Vector(loc.x + 180.0, loc.y, loc.z + 40.0), False, True)
    if state["n"] == 20:
        u.SystemLibrary.execute_console_command(w, "Input.+key F true", None)
    if state["n"] == 22:
        u.SystemLibrary.execute_console_command(w, "Input.-key F true", None)
    if state["n"] == 28:
        pawn = pc.get_controlled_pawn()
        log("after enter pawn=" + str(pawn.get_name() if pawn else None) + " class=" + str(pawn.get_class().get_name() if pawn else None))
        u.SystemLibrary.execute_console_command(w, "Input.+key F true", None)
    if state["n"] == 30:
        u.SystemLibrary.execute_console_command(w, "Input.-key F true", None)
    if state["n"] == 36:
        pawn = pc.get_controlled_pawn()
        log("after exit pawn=" + str(pawn.get_name() if pawn else None) + " class=" + str(pawn.get_class().get_name() if pawn else None))
        traffic_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
        cars = list(u.GameplayStatics.get_all_actors_of_class(w, traffic_cls))
        log("traffic=" + str(len(cars)))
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
