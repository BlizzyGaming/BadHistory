"""Find a nearby position where a hostile is blocked by geometry."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7WO no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    controller = char.get_controller()
    actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
    if not actors:
        u.log("M7WO no hostile")
    else:
        target = actors[0]
        origin = target.get_actor_location()
        found = None
        for dist in [400.0, 700.0, 1000.0, 1400.0]:
            for yaw in range(0, 360, 30):
                rad = yaw * 3.14159265 / 180.0
                dest = u.Vector(origin.x + dist * u.MathLibrary.cos(rad), origin.y + dist * u.MathLibrary.sin(rad), origin.z + 12.0)
                char.set_actor_location(dest, False, True)
                los = controller.line_of_sight_to(target) if controller else True
                if not los:
                    found = dest
                    u.log("M7WO blocked dest=" + str(dest) + " dist=" + str(dist) + " yaw=" + str(yaw) + " hp=" + str(target.health))
                    break
            if found:
                break
        if not found:
            u.log("M7WO no blocked position found hp=" + str(target.health))
        else:
            look = u.MathLibrary.find_look_at_rotation(found, origin)
            face = u.Rotator(0.0, 0.0, look.yaw)
            char.set_actor_rotation(face, False)
            if controller:
                controller.set_control_rotation(face)
    u.log("M7WO done")
