"""Stand at a safer distance from the nearest living hostile and face them."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7AH no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
    actors.sort(key=lambda a: (a.get_actor_location() - char.get_actor_location()).length())
    if not actors:
        u.log("M7AH no hostile")
    else:
        target = actors[0]
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 380.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.log("M7AH dist=" + str(round((target.get_actor_location() - char.get_actor_location()).length(), 1)) + " hp=" + str(target.health) + " armed=" + str(target.armed) + " ammo=" + str(target.loaded_ammo) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered) + " loaded=" + str(char.loaded_ammo) + " playerhp=" + str(char.health))
        for actor in actors:
            u.log("M7AH hostile hp=" + str(actor.health) + " dead=" + str(actor.dead) + " armed=" + str(actor.armed) + " ammo=" + str(actor.loaded_ammo) + " loc=" + str(actor.get_actor_location()))
    u.log("M7AH done")
