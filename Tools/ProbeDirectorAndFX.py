"""Probe combat director instances, ReportDanger, and CombatFX spawning."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7PX no game world")
else:
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    u.log("M7PX directors=" + str(len(directors)))
    now = u.GameplayStatics.get_time_seconds(world)
    for i, d in enumerate(directors):
        u.log("M7PX d" + str(i) + " kind=" + str(d.danger_kind) + " until=" + str(d.danger_until) + " radius=" + str(d.danger_radius) + " point=" + str(d.danger_point) + " now=" + str(now))
    if directors:
        d = directors[0]
        char = u.GameplayStatics.get_player_character(world, 0)
        d.call_method("ReportDanger", (char.get_actor_location(), 2, 2800.0))
        u.log("M7PX after kind=" + str(d.danger_kind) + " until=" + str(d.danger_until) + " radius=" + str(d.danger_radius) + " now=" + str(u.GameplayStatics.get_time_seconds(world)))
    fx_class = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    char = u.GameplayStatics.get_player_character(world, 0)
    spawned = world.spawn_actor(fx_class, char.get_actor_location() + u.Vector(0.0, 0.0, 80.0), u.Rotator(0.0, 0.0, 0.0))
    fx = u.GameplayStatics.get_all_actors_of_class(world, fx_class)
    u.log("M7PX spawned=" + str(spawned) + " fx=" + str(len(fx)))
    if spawned:
        u.log("M7PX life=" + str(getattr(spawned, "life_left", None)) + " life2=" + str(getattr(spawned, "life", None)))
    u.log("M7PX done")
