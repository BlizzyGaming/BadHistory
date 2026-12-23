"""Apply combat damage directly to the nearest pedestrian or hostile."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
try:
    mode = MODE
except NameError:
    mode = "ped"
if not world:
    u.log("M7DMG no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    if mode == "hostile":
        actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
    elif mode == "player":
        char.apply_combat_damage(25.0, 2)
        u.log("M7DMG player hp=" + str(char.health) + " dead=" + str(char.dead))
        actors = []
    else:
        actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not a.dead]
    if mode != "player":
        actors.sort(key=lambda a: (a.get_actor_location() - char.get_actor_location()).length())
        if not actors:
            u.log("M7DMG no target")
        else:
            target = actors[0]
            before = target.health
            target.apply_combat_damage(18.0, 2)
            u.log("M7DMG mode=" + mode + " before=" + str(before) + " after=" + str(target.health) + " dead=" + str(target.dead))
