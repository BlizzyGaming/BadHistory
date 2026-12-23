"""Sample civilian and traffic reactions while director danger is active."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7PN no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    now = u.GameplayStatics.get_time_seconds(world)
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    d = directors[0] if directors else None
    u.log("M7PN now=" + str(now) + " until=" + str(d.danger_until if d else None) + " kind=" + str(d.danger_kind if d else None) + " player=" + str(char.get_actor_location()) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    codes = {}
    near = 0
    panic = 0
    flee = 0
    talking = 0
    for p in peds:
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        code = int(p.reaction_code)
        codes[code] = codes.get(code, 0) + 1
        if p.talking:
            talking += 1
        speed = p.get_velocity().length()
        if dist < 2800:
            near += 1
            if code > 4:
                panic += 1
            if speed > 300:
                flee += 1
            if near <= 12:
                u.log("M7PN ped dist=" + str(round(dist, 1)) + " code=" + str(code) + " talk=" + str(p.talking) + " hp=" + str(p.health) + " dead=" + str(p.dead) + " speed=" + str(round(speed, 1)) + " hold=" + str(getattr(p, "combat_hold", None)))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    reacting = 0
    for car in cars:
        dist = (car.get_actor_location() - char.get_actor_location()).length()
        if car.combat_react_until > now:
            reacting += 1
        if dist < 2800:
            u.log("M7PN car dist=" + str(round(dist, 1)) + " until=" + str(car.combat_react_until) + " mode=" + str(car.combat_react_mode) + " speed=" + str(round(car.get_velocity().length(), 1)))
    u.log("M7PN codes=" + str(codes) + " near=" + str(near) + " panic=" + str(panic) + " flee=" + str(flee) + " talking=" + str(talking) + " reacting=" + str(reacting) + " cars=" + str(len(cars)) + " peds=" + str(len(peds)))
    u.log("M7PN done")
