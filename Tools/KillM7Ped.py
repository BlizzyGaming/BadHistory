"""Kill the nearest living pedestrian for ragdoll testing."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7KP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    best = None
    best_d = 1e12
    for p in peds:
        if p.dead:
            continue
        d = (p.get_actor_location() - char.get_actor_location()).length()
        if d < best_d:
            best = p
            best_d = d
    if not best:
        u.log("M7KP no ped")
    else:
        loc = best.get_actor_location()
        char.set_actor_location(u.Vector(loc.x - 220.0, loc.y, loc.z + 10.0), False, True)
        best.call_method("ApplyCombatDamage", (60.0, 2))
        u.log("M7KP dist=" + str(round(best_d, 1)) + " hp=" + str(best.health) + " dead=" + str(best.dead) + " loc=" + str(best.get_actor_location()))
