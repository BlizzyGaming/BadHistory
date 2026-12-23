"""Equip isn't done here; face the nearest living hostile and fire."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7SH no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
    actors.sort(key=lambda a: (a.get_actor_location() - char.get_actor_location()).length())
    if not actors:
        u.log("M7SH no hostile")
    else:
        target = actors[0]
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 220.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
        u.log("M7SH dist=" + str(round((loc - dest).length(), 1)) + " hp=" + str(target.health) + " slot=" + str(char.weapon_slot) + " loaded=" + str(char.loaded_ammo))
