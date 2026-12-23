"""Sample population, traffic, player combat state, and leftover FX."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7W no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7W slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered) + " ammo=" + str(char.loaded_ammo) + "/" + str(char.reserve_ammo) + " hp=" + str(char.health) + " dead=" + str(char.dead))
    gun = char.gun_mesh
    u.log("M7W gun=" + str(gun.get_name() if gun else None) + " mesh=" + str(gun.static_mesh.get_name() if gun and gun.static_mesh else None))
    if gun:
        fwd = gun.get_forward_vector()
        u.log("M7W gun dot=" + str(fwd.dot(char.get_actor_forward_vector())) + " relrot=" + str(gun.get_editor_property("relative_rotation")))
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
    car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
    hosts = list(u.GameplayStatics.get_all_actors_of_class(world, host_cls))
    cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
    fxs = list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls))
    shots = list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls))
    dead = sum(1 for p in peds if p.dead)
    u.log("M7W peds=" + str(len(peds)) + " dead=" + str(dead) + " hostiles=" + str(len(hosts)) + " cars=" + str(len(cars)) + " fx=" + str(len(fxs)) + " shots=" + str(len(shots)))
    director = u.GameplayStatics.get_actor_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    if director:
        u.log("M7W blood=" + str(director.blood_level) + " debug=" + str(director.debug_damage))
