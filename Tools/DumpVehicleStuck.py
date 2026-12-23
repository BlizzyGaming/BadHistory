"""Dump Silverline movement inputs and nearby blocking actors."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.log("M7VS pawn=" + str(pawn.get_class().get_name() if pawn else None) + " speed=" + str(round(pawn.get_velocity().length(), 1) if pawn else None) + " loc=" + str(pawn.get_actor_location() if pawn else None) + " yaw=" + str(round(pawn.get_actor_rotation().yaw, 1) if pawn else None))
if pawn and pawn.get_class().get_name().startswith("BP_Silverline"):
    move = pawn.get_editor_property("vehicle_movement_component")
    for name in ["get_throttle_input", "get_brake_input", "get_steering_input", "get_handbrake_input"]:
        try:
            u.log("M7VS " + name + "=" + str(getattr(move, name)()))
        except Exception as exc:
            u.log("M7VS " + name + " err " + repr(exc))
    nearby = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        if actor == pawn:
            continue
        dist = (actor.get_actor_location() - pawn.get_actor_location()).length()
        if dist < 450.0:
            nearby.append((dist, actor.get_class().get_name(), actor.get_name()))
    nearby.sort()
    for dist, cls, name in nearby[:12]:
        u.log("M7VS near " + cls + " " + name + " dist=" + str(round(dist, 1)))
u.log("M7VS done")
