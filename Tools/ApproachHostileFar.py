"""Stand farther from hostiles so gunfire can be tested without immediate melee death."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7AF no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
    actors.sort(key=lambda a: a.health)
    if not actors:
        u.log("M7AF no hostile")
    else:
        target = actors[0]
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 720.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        los = controller.line_of_sight_to(target) if controller else None
        u.log("M7AF dist=" + str(round((target.get_actor_location() - char.get_actor_location()).length(), 1)) + " hp=" + str(target.health) + " armed=" + str(target.armed) + " ammo=" + str(target.loaded_ammo) + " reloading=" + str(getattr(target, "reloading", None)) + " los=" + str(los) + " playerhp=" + str(char.health) + " loaded=" + str(char.loaded_ammo))
    u.log("M7AF done")
