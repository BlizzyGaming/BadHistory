"""Dump pedestrian, traffic, and hostile counts after combat."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7WC no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    dead_peds = sum(1 for p in peds if p.dead)
    dead_host = sum(1 for h in hostiles if h.dead)
    u.log("M7WC hp=" + str(char.health) + " dead=" + str(char.dead) + " loc=" + str(char.get_actor_location()) + " slot=" + str(char.weapon_slot) + " loaded=" + str(char.loaded_ammo))
    u.log("M7WC peds=" + str(len(peds)) + " deadpeds=" + str(dead_peds) + " cars=" + str(len(cars)) + " hostiles=" + str(len(hostiles)) + " deadhost=" + str(dead_host))
    u.log("M7WC done")
