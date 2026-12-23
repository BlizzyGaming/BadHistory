"""Spawn a combat FX actor and report whether it exists."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FX no game world")
else:
    cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    u.log("M7FX class=" + str(cls))
    char = u.GameplayStatics.get_player_character(world, 0)
    loc = char.get_actor_location()
    actor = u.GameplayStatics.begin_deferred_actor_spawn_from_class(world, cls, u.Transform(loc), u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, char)
    if actor:
        actor = u.GameplayStatics.finish_spawning_actor(actor, u.Transform(loc))
    fx = u.GameplayStatics.get_all_actors_of_class(world, cls)
    u.log("M7FX spawned=" + str(bool(actor)) + " count=" + str(len(fx)))
    if fx:
        u.log("M7FX life=" + str(fx[0].life_left) + " loc=" + str(fx[0].get_actor_location()))
    u.log("M7FX done")
