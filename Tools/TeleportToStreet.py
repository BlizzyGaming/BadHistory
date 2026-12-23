"""Move the player onto a nearby street with pedestrians and traffic."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TS no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    best = None
    best_score = 1e12
    for ped in peds:
        loc = ped.get_actor_location()
        car_dist = min(((car.get_actor_location() - loc).length() for car in cars), default=99999.0)
        score = car_dist
        if score < best_score:
            best = ped
            best_score = score
    if not best:
        u.log("M7TS no pedestrian")
    else:
        loc = best.get_actor_location()
        dest = u.Vector(loc.x - 180.0, loc.y, loc.z + 12.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.log("M7TS dest=" + str(dest) + " ped=" + str(loc) + " car_dist=" + str(round(best_score, 1)) + " talk=" + str(best.talking) + " hp=" + str(best.health))
    u.log("M7TS done")
