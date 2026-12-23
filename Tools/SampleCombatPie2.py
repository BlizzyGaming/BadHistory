"""Sample combat spawn, health, pedestrians, traffic, and regression markers."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7S2 no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    u.log("M7S2 pawn=" + str(pawn.get_class().get_name() if pawn else None))
    if char:
        u.log("M7S2 char hp=" + str(char.health) + "/" + str(char.max_health) + " slot=" + str(char.weapon_slot) + " name=" + str(char.weapon_name) + " holstered=" + str(char.holstered) + " loaded=" + str(char.loaded_ammo) + " reserve=" + str(char.reserve_ammo) + " aiming=" + str(char.aiming) + " blocking=" + str(char.blocking) + " combo=" + str(char.combo_index) + " dead=" + str(char.dead) + " reloading=" + str(char.reloading))
        u.log("M7S2 char loc=" + str(char.get_actor_location()) + " speed=" + str(char.get_velocity().length()))
        boom = char.get_editor_property("camera_boom")
        cam = char.get_editor_property("follow_camera")
        u.log("M7S2 boom=" + str(boom.get_editor_property("target_arm_length")) + " offset=" + str(boom.get_editor_property("socket_offset")) + " fov=" + str(cam.get_editor_property("field_of_view")))
        try:
            body = char.gun_body
            u.log("M7S2 gun visible=" + str(bool(body and body.is_visible())) + " socket=" + str(body.get_attach_socket_name() if body else None))
        except Exception as exc:
            u.log("M7S2 gun err " + repr(exc))

    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    u.log("M7S2 hostiles=" + str(len(hostiles)))
    for h in hostiles:
        gun = None
        try:
            gun = h.gun_mesh
        except Exception:
            gun = None
        u.log("M7S2 hostile slot=" + str(h.weapon_slot) + " armed=" + str(h.armed) + " hp=" + str(h.health) + " ammo=" + str(h.loaded_ammo) + "/" + str(h.reserve_ammo) + " dead=" + str(h.dead) + " loc=" + str(h.get_actor_location()) + " gun=" + str(bool(gun)))

    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    codes = {}
    walk = idle = dead = 0
    hp_ok = 0
    for p in peds:
        codes[p.reaction_code] = codes.get(p.reaction_code, 0) + 1
        if p.dead:
            dead += 1
        elif p.get_velocity().length() > 20:
            walk += 1
        else:
            idle += 1
        if p.health >= 59.0 and p.max_health >= 59.0:
            hp_ok += 1
    u.log("M7S2 peds=" + str(len(peds)) + " idle=" + str(idle) + " walk=" + str(walk) + " dead=" + str(dead) + " hp_ok=" + str(hp_ok) + " codes=" + str(codes))

    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    lights = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C"))
    silver = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C"))
    seated = 0
    high = 0
    for car in cars:
        for comp in car.get_components_by_class(u.SkeletalMeshComponent):
            if comp.get_name() != "Mesh":
                seated += 1
                if comp.get_editor_property("relative_location").z > 130:
                    high += 1
    hidden = 0
    for light in lights:
        try:
            lamp = light.get_editor_property("lamp_mesh")
            if not (lamp and lamp.is_visible()):
                hidden += 1
        except Exception:
            hidden += 1
    visible_spheres = 0
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        for comp in actor.get_components_by_class(u.StaticMeshComponent):
            mesh = comp.get_editor_property("static_mesh")
            if mesh and "Sphere" in mesh.get_name() and comp.is_visible() and not actor.get_editor_property("hidden"):
                visible_spheres += 1
    u.log("M7S2 cars=" + str(len(cars)) + " seated=" + str(seated) + " high=" + str(high) + " lights=" + str(len(lights)) + " hidden=" + str(hidden) + " silver=" + str(len(silver)) + " vis_spheres=" + str(visible_spheres))
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    if directors:
        d = directors[0]
        u.log("M7S2 danger kind=" + str(d.danger_kind) + " until=" + str(d.danger_until) + " radius=" + str(d.danger_radius))
    u.log("M7S2 done")
