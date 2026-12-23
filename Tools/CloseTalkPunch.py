"""Move within punch range of the talking pedestrian and face them."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7CP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if p.talking and not p.dead]
    if not peds:
        peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
        peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    if not peds:
        u.log("M7CP no ped")
    else:
        target = peds[0]
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 80.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        look = u.MathLibrary.find_look_at_rotation(dest, loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        controller = char.get_controller()
        if controller:
            controller.set_control_rotation(face)
        u.log("M7CP dist=" + str(round((target.get_actor_location() - char.get_actor_location()).length(), 1)) + " talk=" + str(target.talking) + " hp=" + str(target.health) + " holstered=" + str(char.holstered))
    u.log("M7CP done")
