"""Teleport next to the nearest living target and punch on the same frame."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
try:
    mode = MODE
except NameError:
    mode = "ped"
if not world:
    u.log("M7PN no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    if mode == "hostile":
        actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
        actors.sort(key=lambda a: (a.armed, (a.get_actor_location() - char.get_actor_location()).length()))
        target = actors[0] if actors else None
    else:
        actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not a.dead]
        actors.sort(key=lambda a: (a.get_actor_location() - char.get_actor_location()).length())
        target = actors[0] if actors else None
    if not target:
        u.log("M7PN no target")
    else:
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 65.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
        u.log("M7PN mode=" + mode + " dist=" + str(round((target.get_actor_location() - dest).length(), 1)) + " hp=" + str(target.health) + " yaw=" + str(look.yaw))
