import unreal as u
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
u.log("M7TH slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo) + " aiming=" + str(char.aiming))
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    if p.get_name() in ("BP_Pedestrian_C_0", "BP_Pedestrian_C_1") or p.health < 60.0 or p.dead:
        u.log("M7TH " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(p.wound_count))
fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
u.log("M7TH fx=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls)))) + " shots=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls)))))
