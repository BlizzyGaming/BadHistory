"""Face the nearest living hostile and log line of sight."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FH no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    controller = char.get_controller()
    hostiles = [h for h in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not h.dead]
    if not hostiles:
        u.log("M7FH no living hostile")
    else:
        target = min(hostiles, key=lambda h: (h.get_actor_location() - char.get_actor_location()).length())
        look = u.MathLibrary.find_look_at_rotation(char.get_actor_location(), target.get_actor_location())
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        if controller:
            controller.set_control_rotation(face)
        los = controller.line_of_sight_to(target) if controller else None
        u.log("M7FH hp=" + str(target.health) + " dist=" + str(round((target.get_actor_location() - char.get_actor_location()).length(), 1)) + " los=" + str(los) + " playerhp=" + str(char.health) + " loaded=" + str(char.loaded_ammo) + " dead=" + str(target.dead))
    u.log("M7FH done")
