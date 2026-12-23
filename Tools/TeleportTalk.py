"""Move the player close enough to talk to the nearest living pedestrian."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TT no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
    peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    if not peds:
        u.log("M7TT no ped")
    else:
        target = peds[0]
        loc = target.get_actor_location()
        dest = u.Vector(loc.x - 55.0, loc.y, loc.z + 8.0)
        char.set_actor_location(dest, False, True)
        u.log("M7TT dest=" + str(dest) + " ped=" + str(loc) + " dist=" + str(round((loc - dest).length(), 1)) + " talk=" + str(target.talking) + " code=" + str(target.reaction_code))
    u.log("M7TT done")
