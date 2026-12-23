"""Steer and reverse the possessed Silverline away from nearby cars."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
if not pawn or not pawn.get_class().get_name().startswith("BP_Silverline"):
    u.log("M7US not driving")
else:
    move = pawn.get_editor_property("vehicle_movement_component")
    nearby = []
    for car in u.GameplayStatics.get_all_actors_of_class(world, u.Pawn):
        if car == pawn:
            continue
        dist = (car.get_actor_location() - pawn.get_actor_location()).length()
        if dist < 800.0:
            nearby.append(car.get_class().get_name() + ":" + str(round(dist, 1)))
    u.log("M7US nearby=" + ",".join(nearby[:8]))
    move.set_steering_input(1.0)
    move.set_throttle_input(-1.0)
    u.log("M7US reverse steer speed=" + str(round(pawn.get_velocity().length(), 1)) + " loc=" + str(pawn.get_actor_location()) + " yaw=" + str(round(pawn.get_actor_rotation().yaw, 1)))
u.log("M7US done")
