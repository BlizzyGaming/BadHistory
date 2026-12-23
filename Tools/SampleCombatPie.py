"""Sample Milestone 7 combat and regression state during PIE."""
import unreal as u

ues = u.get_editor_subsystem(u.UnrealEditorSubsystem)
world = ues.get_game_world()
if not world:
    u.log("M7S no game world")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7S pawn=" + str(pawn.get_class().get_name() if pawn else None) + " char=" + str(char.get_class().get_name() if char else None))
    if char:
        for prop in ["health", "max_health", "weapon_slot", "holstered", "loaded_ammo", "reserve_ammo", "weapon_name", "b_dead", "aiming", "blocking"]:
            try:
                u.log("M7S char " + prop + "=" + str(char.get_editor_property(prop)))
            except Exception as exc:
                u.log("M7S char " + prop + " err " + repr(exc))
        loc = char.get_actor_location()
        u.log("M7S char loc=" + str(loc))
        mesh = char.get_editor_property("mesh")
        u.log("M7S char anim=" + str(mesh.get_editor_property("anim_class")))
        try:
            boom = char.get_editor_property("camera_boom")
            cam = char.get_editor_property("follow_camera")
            u.log("M7S boom len=" + str(boom.get_editor_property("target_arm_length")) + " offset=" + str(boom.get_editor_property("socket_offset")))
            u.log("M7S fov=" + str(cam.get_editor_property("field_of_view")))
        except Exception as exc:
            u.log("M7S cam err " + repr(exc))

    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    lights = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C"))
    silver = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C"))
    u.log("M7S counts dir=" + str(len(directors)) + " hostile=" + str(len(hostiles)) + " ped=" + str(len(peds)) + " cars=" + str(len(cars)) + " lights=" + str(len(lights)) + " silver=" + str(len(silver)))

    for h in hostiles:
        u.log("M7S hostile loc=" + str(h.get_actor_location()) + " hp=" + str(h.get_editor_property("health")) + " armed=" + str(h.get_editor_property("armed")) + " dead=" + str(h.get_editor_property("b_dead")) + " slot=" + str(h.get_editor_property("weapon_slot")))

    walk = idle = flee = dead = 0
    for p in peds:
        speed = p.get_velocity().length()
        code = p.get_editor_property("reaction_code")
        if p.get_editor_property("b_dead"):
            dead += 1
        elif code > 1:
            flee += 1
        elif speed > 20:
            walk += 1
        else:
            idle += 1
        anim = p.get_editor_property("mesh").get_editor_property("anim_class")
        if "ABP_NPCLocomotion" not in str(anim):
            u.log("M7S ped anim mismatch " + str(anim))
    u.log("M7S peds idle=" + str(idle) + " walk=" + str(walk) + " flee=" + str(flee) + " dead=" + str(dead))

    seated = 0
    for car in cars:
        comps = car.get_components_by_class(u.SkeletalMeshComponent)
        for comp in comps:
            if comp.get_name() != "Mesh" and "SkeletalMesh" in comp.get_class().get_name():
                seated += 1
                rel = comp.get_editor_property("relative_location")
                if rel.z > 130:
                    u.log("M7S driver high z=" + str(rel.z))
    u.log("M7S driver meshes=" + str(seated))

    hidden = 0
    visible = 0
    for light in lights:
        try:
            lamp = light.get_editor_property("lamp_mesh")
            if lamp and lamp.is_visible():
                visible += 1
            else:
                hidden += 1
        except Exception:
            hidden += 1
    u.log("M7S lights hidden=" + str(hidden) + " visible=" + str(visible))

    # gray sphere scan
    spheres = 0
    visible_spheres = 0
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor):
        pass
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        for comp in actor.get_components_by_class(u.StaticMeshComponent):
            mesh = comp.get_editor_property("static_mesh")
            if mesh and "Sphere" in mesh.get_name():
                spheres += 1
                if comp.is_visible() and not actor.get_editor_property("hidden"):
                    visible_spheres += 1
                    u.log("M7S visible sphere " + actor.get_name() + " " + actor.get_class().get_name())
    u.log("M7S spheres=" + str(spheres) + " visible=" + str(visible_spheres))
    u.log("M7S done")
