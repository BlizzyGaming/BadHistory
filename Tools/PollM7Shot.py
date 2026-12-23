"""Poll ammo and live CombatShot actors after a fire press."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7POLL no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shots = list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls))
    fxs = list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls))
    u.log("M7POLL loaded=" + str(char.loaded_ammo) + " shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
    for s in shots[:4]:
        flash = tracer = None
        try:
            flash = s.flash_mesh
        except Exception as exc:
            flash = "err " + repr(exc)
        try:
            tracer = s.tracer_mesh
        except Exception as exc:
            tracer = "err " + repr(exc)
        u.log(
            "M7POLL shot loc=" + str(s.get_actor_location())
            + " rot=" + str(s.get_actor_rotation())
            + " dmg=" + str(s.shot_damage)
            + " range=" + str(s.shot_range)
            + " impact=" + str(s.impact_point)
            + " end=" + str(s.trace_end)
            + " life=" + str(s.life_left)
            + " flash=" + str(flash)
            + " tracer=" + str(tracer)
        )
        # brute property dump
        for name in ("impact_point", "ImpactPoint", "trace_end", "TraceEnd"):
            try:
                u.log("M7POLL prop " + name + "=" + str(s.get_editor_property(name)))
            except Exception as exc:
                u.log("M7POLL prop " + name + " fail")
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
        if p.get_name() in ("BP_Pedestrian_C_0", "BP_Pedestrian_C_1"):
            u.log("M7POLL " + p.get_name() + " hp=" + str(p.health) + " wounds=" + str(p.wound_count))
