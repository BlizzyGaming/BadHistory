"""Log health of the two clustered civilians after a shot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7HP no world")
else:
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7HP loaded=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming))
    for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
        if p.get_name() in ("BP_Pedestrian_C_0", "BP_Pedestrian_C_1") or p.health < 60.0 or p.dead:
            u.log("M7HP " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(getattr(p, "wound_count", None)) + " loc=" + str(p.get_actor_location()))
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    u.log("M7HP shots=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls)))) + " fx=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls)))))
