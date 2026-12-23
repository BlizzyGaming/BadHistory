"""Apply lethal combat damage to the nearest living hostile and report defeat state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7KH no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    actors = [a for a in u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")) if not a.dead]
    actors.sort(key=lambda a: (a.get_actor_location() - char.get_actor_location()).length())
    if not actors:
        u.log("M7KH no hostile")
    else:
        target = actors[0]
        before = target.health
        target.call_method("ApplyCombatDamage", (80.0, 2))
        mesh = target.mesh
        mode = None
        try:
            mode = str(mesh.get_editor_property("animation_mode"))
        except Exception as exc:
            mode = repr(exc)
        move = None
        try:
            move = str(target.character_movement.movement_mode)
        except Exception as exc:
            move = repr(exc)
        u.log("M7KH before=" + str(before) + " after=" + str(target.health) + " dead=" + str(target.dead) + " speed=" + str(round(target.get_velocity().length(), 1)) + " anim=" + str(mode) + " move=" + str(move))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    u.log("M7KH cars=" + str(len(cars)))
    u.log("M7KH done")
