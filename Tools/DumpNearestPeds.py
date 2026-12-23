"""Dump nearest pedestrians with combat reaction state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7NP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    now = u.GameplayStatics.get_time_seconds(world)
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    d = directors[0] if directors else None
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    u.log("M7NP now=" + str(now) + " until=" + str(d.danger_until if d else None) + " kind=" + str(d.danger_kind if d else None) + " loaded=" + str(char.loaded_ammo) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered) + " aiming=" + str(char.aiming) + " fx=" + str(len(fx)) + " hp=" + str(char.health) + " loc=" + str(char.get_actor_location()))
    peds = list(u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")))
    peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    for p in peds[:8]:
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        u.log("M7NP ped dist=" + str(round(dist, 1)) + " code=" + str(p.reaction_code) + " talk=" + str(p.talking) + " hp=" + str(p.health) + " dead=" + str(p.dead) + " speed=" + str(round(p.get_velocity().length(), 1)) + " hold=" + str(p.combat_hold) + " panic=" + str(p.panic_delay))
    cars = list(u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")))
    cars.sort(key=lambda c: (c.get_actor_location() - char.get_actor_location()).length())
    reacting = 0
    for car in cars:
        if car.combat_react_until > now:
            reacting += 1
    for car in cars[:4]:
        dist = (car.get_actor_location() - char.get_actor_location()).length()
        u.log("M7NP car dist=" + str(round(dist, 1)) + " until=" + str(car.combat_react_until) + " mode=" + str(car.combat_react_mode) + " speed=" + str(round(car.get_velocity().length(), 1)))
    codes = {}
    panic = 0
    flee = 0
    for p in peds:
        code = int(p.reaction_code)
        codes[code] = codes.get(code, 0) + 1
        if code > 4:
            panic += 1
        if p.get_velocity().length() > 300:
            flee += 1
    u.log("M7NP codes=" + str(codes) + " panic=" + str(panic) + " flee=" + str(flee) + " reacting=" + str(reacting) + " cars=" + str(len(cars)) + " peds=" + str(len(peds)))
    u.log("M7NP done")
