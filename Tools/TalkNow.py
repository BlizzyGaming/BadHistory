"""Stand next to a pedestrian, press E, and report conversation state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TN no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7TN char=" + str(char.get_class().get_name() if char else None) + " holstered=" + str(getattr(char, "holstered", None)) + " slot=" + str(getattr(char, "weapon_slot", None)))
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
    if char and peds:
        peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        target = peds[0]
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 50.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        pops = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Population.BP_Population_C"))
        caption = pops[0].caption if pops else None
        u.log("M7TN before dist=" + str(round((target.get_actor_location() - char.get_actor_location()).length(), 1)) + " caption=" + str(caption) + " code=" + str(target.reaction_code))
        u.SystemLibrary.execute_console_command(world, "Input.+key E true", None)
        u.log("M7TN pressed E")
    u.log("M7TN done")
