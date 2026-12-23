"""Try alternate PIE spawn APIs for combat FX."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FX2 no game world")
else:
    cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    char = u.GameplayStatics.get_player_character(world, 0)
    loc = char.get_actor_location() + u.Vector(0.0, 0.0, 90.0)
    names = [n for n in dir(u.GameplayStatics) if "spawn" in n.lower() or "actor" in n.lower()]
    u.log("M7FX2 statics=" + ",".join(names[:40]))
    spawned = None
    try:
        spawned = u.EditorLevelLibrary.spawn_actor_from_class(cls, loc)
        u.log("M7FX2 editor_spawn=" + str(spawned))
    except Exception as exc:
        u.log("M7FX2 editor_spawn_err " + repr(exc))
    if not spawned:
        try:
            spawned = world.spawn_actor(cls, loc, u.Rotator(0.0, 0.0, 0.0))
            u.log("M7FX2 world_spawn=" + str(spawned))
        except Exception as exc:
            u.log("M7FX2 world_spawn_err " + repr(exc))
    fx = u.GameplayStatics.get_all_actors_of_class(world, cls)
    u.log("M7FX2 count=" + str(len(fx)))
    if fx:
        u.log("M7FX2 life=" + str(getattr(fx[0], "life_left", "missing")) + " loc=" + str(fx[0].get_actor_location()))
    u.log("M7FX2 done")
