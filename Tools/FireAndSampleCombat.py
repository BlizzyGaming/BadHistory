"""Fire once and immediately sample FX, panic, traffic, and ammo."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FS no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    before = int(char.loaded_ammo)
    u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton true", None)
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    u.SystemLibrary.execute_console_command(world, "Input.+key LeftMouseButton false", None)
    now = u.GameplayStatics.get_time_seconds(world)
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    d = directors[0] if directors else None
    u.log("M7FS loaded " + str(before) + "->" + str(char.loaded_ammo) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered) + " fx=" + str(len(fx)))
    if d:
        u.log("M7FS danger until=" + str(d.danger_until) + " kind=" + str(d.danger_kind) + " radius=" + str(d.danger_radius) + " now=" + str(now))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    near = 0
    panic = 0
    for p in peds:
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        if dist < 1800:
            near += 1
            if p.reaction_code > 4:
                panic += 1
            u.log("M7FS ped dist=" + str(round(dist, 1)) + " code=" + str(p.reaction_code) + " talk=" + str(p.talking) + " hp=" + str(p.health) + " speed=" + str(round(p.get_velocity().length(), 1)))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    reacting = 0
    near_cars = 0
    for car in cars:
        dist = (car.get_actor_location() - char.get_actor_location()).length()
        if dist < 2300:
            near_cars += 1
        if car.combat_react_until > now:
            reacting += 1
            u.log("M7FS car react dist=" + str(round(dist, 1)) + " mode=" + str(car.combat_react_mode) + " speed=" + str(round(car.get_velocity().length(), 1)))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for h in hostiles:
        u.log("M7FS hostile dist=" + str(round((h.get_actor_location() - char.get_actor_location()).length(), 1)) + " hp=" + str(h.health) + " dead=" + str(h.dead) + " armed=" + str(h.armed))
    u.log("M7FS nearpeds=" + str(near) + " panic=" + str(panic) + " nearcars=" + str(near_cars) + " reacting=" + str(reacting) + " cars=" + str(len(cars)))
    u.log("M7FS loc=" + str(char.get_actor_location()))
    u.log("M7FS done")
