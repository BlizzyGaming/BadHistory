"""Place one living hostile on open street in front of the player."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7IH no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    start = u.Vector(-1600.0, -3000.0, 104.15)
    char.set_actor_location(start, False, True)
    face = u.Rotator(0.0, 0.0, 0.0)
    char.set_actor_rotation(face, False)
    controller = char.get_controller()
    if controller:
        controller.set_control_rotation(face)
    hostiles = [h for h in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not h.dead]
    hostiles.sort(key=lambda h: (0 if not h.armed else 1, h.health))
    if not hostiles:
        u.log("M7IH no living hostile")
    else:
        target = hostiles[0]
        dest = u.Vector(-1100.0, -3000.0, 104.15)
        target.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(char.get_actor_location(), target.get_actor_location())
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        if controller:
            controller.set_control_rotation(face)
        los = controller.line_of_sight_to(target) if controller else None
        u.log("M7IH target hp=" + str(target.health) + " armed=" + str(target.armed) + " ammo=" + str(target.loaded_ammo) + " dist=" + str(round((target.get_actor_location() - char.get_actor_location()).length(), 1)) + " los=" + str(los) + " playerhp=" + str(char.health) + " loaded=" + str(char.loaded_ammo) + " holstered=" + str(char.holstered))
    u.log("M7IH done")
