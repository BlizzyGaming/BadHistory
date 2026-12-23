"""Sample FX, panic, traffic, ammo, and hostiles after a combat event."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7SS no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    now = u.GameplayStatics.get_time_seconds(world)
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    d = directors[0] if directors else None
    u.log("M7SS loaded=" + str(char.loaded_ammo) + " reserve=" + str(char.reserve_ammo) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered) + " aiming=" + str(char.aiming) + " hp=" + str(char.health) + " dead=" + str(char.dead) + " fx=" + str(len(fx)))
    if d:
        u.log("M7SS danger until=" + str(d.danger_until) + " kind=" + str(d.danger_kind) + " radius=" + str(d.danger_radius) + " now=" + str(now) + " point=" + str(d.danger_point))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    near = 0
    panic = 0
    talking = 0
    for p in peds:
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        if p.talking:
            talking += 1
        if dist < 1800:
            near += 1
            if p.reaction_code > 4:
                panic += 1
            u.log("M7SS ped dist=" + str(round(dist, 1)) + " code=" + str(p.reaction_code) + " talk=" + str(p.talking) + " hp=" + str(p.health) + " dead=" + str(p.dead) + " speed=" + str(round(p.get_velocity().length(), 1)))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    reacting = 0
    near_cars = 0
    for car in cars:
        dist = (car.get_actor_location() - char.get_actor_location()).length()
        if dist < 2300:
            near_cars += 1
            u.log("M7SS car dist=" + str(round(dist, 1)) + " until=" + str(car.combat_react_until) + " mode=" + str(car.combat_react_mode) + " speed=" + str(round(car.get_velocity().length(), 1)))
        if car.combat_react_until > now:
            reacting += 1
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for h in hostiles:
        u.log("M7SS hostile dist=" + str(round((h.get_actor_location() - char.get_actor_location()).length(), 1)) + " hp=" + str(h.health) + " dead=" + str(h.dead) + " armed=" + str(h.armed) + " ammo=" + str(getattr(h, "loaded_ammo", None)))
    u.log("M7SS nearpeds=" + str(near) + " panic=" + str(panic) + " talking=" + str(talking) + " nearcars=" + str(near_cars) + " reacting=" + str(reacting) + " cars=" + str(len(cars)) + " peds=" + str(len(peds)))
    u.log("M7SS done")
