"""Check Silverline exit speed and nearby blockers."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
u.log("M7EX pawn=" + str(pawn.get_class().get_name() if pawn else None) + " speed=" + str(round(pawn.get_velocity().length(), 1) if pawn else None) + " loc=" + str(pawn.get_actor_location() if pawn else None) + " yaw=" + str(round(pawn.get_actor_rotation().yaw, 1) if pawn else None))
if pawn and pawn.get_class().get_name().startswith("BP_Silverline"):
    try:
        u.log("M7EX held=" + str(pawn.get_editor_property("interaction_held")) + " exitspeed=" + str(pawn.get_editor_property("exit_speed")))
    except Exception as exc:
        u.log("M7EX held err " + repr(exc))
    right = pawn.get_actor_right_vector()
    loc = pawn.get_actor_location()
    exit_loc = loc + right * 185.0
    u.log("M7EX exitloc=" + str(exit_loc))
    nearby = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        if actor == pawn:
            continue
        dist = (actor.get_actor_location() - exit_loc).length()
        if dist < 250.0:
            nearby.append((dist, actor.get_class().get_name(), actor.get_name()))
    nearby.sort()
    for dist, cls, name in nearby[:10]:
        u.log("M7EX near_exit " + cls + " " + name + " dist=" + str(round(dist, 1)))
    try:
        f_down = pc.is_input_key_down(u.Key("F"))
        u.log("M7EX f_down=" + str(f_down))
    except Exception as exc:
        u.log("M7EX f_down err " + repr(exc))
u.log("M7EX done")
