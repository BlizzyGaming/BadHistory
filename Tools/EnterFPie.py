"""Move to a Silverline door and press F to enter."""
import unreal as u

def log(msg):
    u.log("ENTERF " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
player = u.GameplayStatics.get_player_pawn(world, 0)
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
car = min(silvers, key=lambda actor: (actor.get_actor_location() - player.get_actor_location()).length())
door = car.get_actor_location() + car.get_actor_right_vector() * -145.0 + u.Vector(0.0, 0.0, 90.0)
player.set_actor_location(door, False, True)
log("pawn=" + str(player.get_class().get_name()) + " can_enter=" + str(car.get_editor_property("can_enter")) + " dist=" + str(round((car.get_actor_location() - player.get_actor_location()).length(), 1)))
