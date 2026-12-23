"""Dump Silverline can_enter after standing at the door."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
player = u.GameplayStatics.get_player_pawn(world, 0)
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
car = min(silvers, key=lambda actor: (actor.get_actor_location() - player.get_actor_location()).length())
u.log("M7CE can_enter=" + str(car.get_editor_property("can_enter")) + " dist=" + str(round((car.get_actor_location() - player.get_actor_location()).length(), 1)) + " pawn=" + player.get_class().get_name())
