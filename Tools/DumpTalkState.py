"""Dump pedestrian conversation state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TK no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    talking = 0
    near = 0
    for p in peds:
        dist = (p.get_actor_location() - char.get_actor_location()).length() if char else 99999
        if p.talking:
            talking += 1
            u.log("M7TK talking dist=" + str(round(dist, 1)) + " code=" + str(p.reaction_code))
        if dist < 250:
            near += 1
            u.log("M7TK near dist=" + str(round(dist, 1)) + " talk=" + str(p.talking) + " code=" + str(p.reaction_code))
    pops = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Population.BP_Population_C"))
    caption = None
    if pops:
        try:
            caption = pops[0].caption
        except Exception as exc:
            caption = repr(exc)
    u.log("M7TK talking=" + str(talking) + " near=" + str(near) + " caption=" + str(caption))
    u.log("M7TK done")
