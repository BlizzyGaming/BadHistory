"""Spawn a combat FX actor and log whether it exists."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FX no game world")
else:
    try:
        fx_class = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
        char = u.GameplayStatics.get_player_character(world, 0)
        loc = char.get_actor_location() + u.Vector(0.0, 0.0, 90.0)
        spawned = u.GameplayStatics.begin_deferred_actor_spawn_from_class(world, fx_class, u.Transform(loc, u.Rotator(0.0, 0.0, 0.0), u.Vector(1.0, 1.0, 1.0)))
        if spawned:
            spawned = u.GameplayStatics.finish_spawning_actor(spawned, u.Transform(loc, u.Rotator(0.0, 0.0, 0.0), u.Vector(1.0, 1.0, 1.0)))
        fx = u.GameplayStatics.get_all_actors_of_class(world, fx_class)
        u.log("M7FX spawned=" + str(spawned) + " count=" + str(len(fx)))
        if spawned:
            u.log("M7FX life_left=" + str(getattr(spawned, "life_left", "missing")) + " life=" + str(getattr(spawned, "life", "missing")))
    except Exception as exc:
        u.log("M7FX err " + repr(exc))
    u.log("M7FX done")
