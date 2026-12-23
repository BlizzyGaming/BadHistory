"""Move the player near a pedestrian or hostile for combat tests."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
try:
    mode = MODE
except NameError:
    mode = "ped"
if not world:
    u.log("M7TP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    target = None
    if mode == "hostile":
        actors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
        for actor in actors:
            if (not actor.dead) and ((mode == "hostile" and not actor.armed) or True):
                if not actor.armed:
                    target = actor
                    break
        if target is None and actors:
            target = actors[0]
    else:
        actors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
        best = None
        best_dist = 1e12
        origin = char.get_actor_location()
        for actor in actors:
            if actor.dead:
                continue
            dist = (actor.get_actor_location() - origin).length()
            if dist < best_dist:
                best = actor
                best_dist = dist
        target = best
    if not target:
        u.log("M7TP no target")
    else:
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 70.0, loc.y, loc.z + 10.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.log("M7TP mode=" + mode + " dest=" + str(dest) + " target=" + str(loc) + " yaw=" + str(look.yaw) + " hp=" + str(getattr(target, "health", None)))
