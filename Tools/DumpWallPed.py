"""Dump pedestrian health after a wall-occlusion shot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7WD no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    controller = char.get_controller()
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    u.log("M7WD playerhp=" + str(char.health) + " loaded=" + str(char.loaded_ammo) + " loc=" + str(char.get_actor_location()))
    for p in peds[:4]:
        los = controller.line_of_sight_to(p) if controller else None
        u.log("M7WD ped hp=" + str(p.health) + " dead=" + str(p.dead) + " los=" + str(los) + " dist=" + str(round((p.get_actor_location() - char.get_actor_location()).length(), 1)) + " code=" + str(p.reaction_code))
    u.log("M7WD done")
