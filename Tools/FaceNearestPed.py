"""Face the nearest living pedestrian for a melee interrupt test."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
    peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    if not peds:
        u.log("M7FP no ped")
    else:
        target = peds[0]
        loc = target.get_actor_location()
        dest = char.get_actor_location()
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.log("M7FP dist=" + str(round((loc - dest).length(), 1)) + " talk=" + str(target.talking) + " code=" + str(target.reaction_code) + " yaw=" + str(look.yaw))
    u.log("M7FP done")
