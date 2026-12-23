import unreal as u
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
shots = list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls))
fxs = list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls))
u.log("M7SN shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
for s in shots[:8]:
    u.log("M7SN shot " + s.get_name() + " loc=" + str(s.get_actor_location()) + " dmg=" + str(s.shot_damage) + " impact=" + str(s.impact_point))
