"""Move the player next to the nearest Silverline."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7CAR no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C"))
    best = None
    best_dist = 1e12
    origin = char.get_actor_location() if char else u.Vector(0, 0, 0)
    for car in cars:
        dist = (car.get_actor_location() - origin).length()
        if dist < best_dist:
            best = car
            best_dist = dist
    if not best or not char:
        u.log("M7CAR missing char or car")
    else:
        loc = best.get_actor_location()
        dest = u.Vector(loc.x + 180.0, loc.y, loc.z + 40.0)
        char.set_actor_location(dest, False, True)
        u.log("M7CAR dest=" + str(dest) + " car=" + str(loc) + " slot=" + str(char.weapon_slot) + " loaded=" + str(char.loaded_ammo) + " reserve=" + str(char.reserve_ammo))
