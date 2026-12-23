"""Place player and a hostile on opposite sides of a solid building."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7WO2 no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    controller = char.get_controller()
    buildings = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor):
        loc = actor.get_actor_location()
        scale = actor.get_actor_scale3d()
        if abs(loc.x + 1600.0) > 2500.0 or abs(loc.y + 3000.0) > 2500.0:
            continue
        if max(scale.x, scale.y, scale.z) < 4.0:
            continue
        buildings.append(actor)
    buildings.sort(key=lambda a: (a.get_actor_location() - char.get_actor_location()).length())
    hostiles = [h for h in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not h.dead]
    if not buildings or not hostiles:
        u.log("M7WO2 missing building=" + str(len(buildings)) + " hostile=" + str(len(hostiles)))
    else:
        building = buildings[0]
        bloc = building.get_actor_location()
        extent = building.get_actor_bounds(False)[1]
        player_loc = u.Vector(bloc.x - extent.x - 180.0, bloc.y, 104.15)
        hostile_loc = u.Vector(bloc.x + extent.x + 180.0, bloc.y, 104.15)
        char.set_actor_location(player_loc, False, True)
        target = hostiles[0]
        target.set_actor_location(hostile_loc, False, True)
        look = u.MathLibrary.find_look_at_rotation(player_loc, hostile_loc)
        face = u.Rotator(0.0, 0.0, look.yaw)
        char.set_actor_rotation(face, False)
        if controller:
            controller.set_control_rotation(face)
        los = controller.line_of_sight_to(target) if controller else None
        u.log("M7WO2 building=" + building.get_name() + " extent=" + str(extent) + " los=" + str(los) + " hp=" + str(target.health) + " dist=" + str(round((hostile_loc - player_loc).length(), 1)) + " loaded=" + str(char.loaded_ammo))
    u.log("M7WO2 done")
