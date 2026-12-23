"""Place player and a pedestrian on opposite sides of a nearby building."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7WP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    controller = char.get_controller()
    buildings = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor):
        loc = actor.get_actor_location()
        if abs(loc.x + 1600.0) > 2800.0 or abs(loc.y + 3000.0) > 2800.0:
            continue
        origin, extent = actor.get_actor_bounds(False)
        if extent.x < 180.0 or extent.y < 180.0 or extent.z < 180.0:
            continue
        buildings.append((actor, origin, extent))
    buildings.sort(key=lambda item: (item[1] - char.get_actor_location()).length())
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")) if not p.dead]
    u.log("M7WP playerhp=" + str(char.health) + " dead=" + str(char.dead) + " buildings=" + str(len(buildings)) + " peds=" + str(len(peds)))
    if not buildings or not peds:
        u.log("M7WP missing actors")
    else:
        actor, origin, extent = buildings[0]
        player_loc = u.Vector(origin.x - extent.x - 160.0, origin.y, 104.15)
        ped_loc = u.Vector(origin.x + extent.x + 160.0, origin.y, 104.15)
        char.set_actor_location(player_loc, False, True)
        target = min(peds, key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        target.set_actor_location(ped_loc, False, True)
        look = u.MathLibrary.find_look_at_rotation(player_loc, ped_loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        if controller:
            controller.set_control_rotation(face)
        los = controller.line_of_sight_to(target) if controller else None
        u.log("M7WP building=" + actor.get_name() + " extent=" + str(extent) + " los=" + str(los) + " pedhp=" + str(target.health) + " dist=" + str(round((ped_loc - player_loc).length(), 1)) + " loaded=" + str(char.loaded_ammo) + " holstered=" + str(char.holstered))
    u.log("M7WP done")
