"""Sample weapon meshes, audio-related combat state, and NPC death physics."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7P no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    u.log("M7P pawn=" + str(pawn.get_class().get_name() if pawn else None))
    if char:
        gun = None
        try:
            gun = char.gun_mesh
        except Exception as exc:
            u.log("M7P gun_mesh err " + repr(exc))
        mesh_name = None
        socket = None
        rel = None
        rot = None
        muzzle = None
        vis = None
        if gun:
            sm = gun.get_editor_property("static_mesh")
            mesh_name = sm.get_name() if sm else None
            socket = str(gun.get_attach_socket_name())
            rel = gun.get_editor_property("relative_location")
            rot = gun.get_editor_property("relative_rotation")
            vis = gun.is_visible()
            try:
                muzzle = gun.get_socket_location("Muzzle")
            except Exception as exc:
                muzzle = "err " + repr(exc)
        u.log(
            "M7P char hp=" + str(char.health)
            + " slot=" + str(char.weapon_slot)
            + " name=" + str(char.weapon_name)
            + " holstered=" + str(char.holstered)
            + " loaded=" + str(char.loaded_ammo)
            + " reserve=" + str(char.reserve_ammo)
            + " reloading=" + str(char.reloading)
            + " dead=" + str(char.dead)
            + " loc=" + str(char.get_actor_location())
            + " speed=" + str(round(char.get_velocity().length(), 1))
        )
        u.log("M7P gun mesh=" + str(mesh_name) + " vis=" + str(vis) + " socket=" + str(socket) + " rel=" + str(rel) + " rot=" + str(rot) + " muzzle=" + str(muzzle))

    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    dead = 0
    walk = 0
    for p in peds:
        mesh = p.get_editor_property("mesh")
        simulating = False
        try:
            simulating = mesh.is_simulating_physics()
        except Exception:
            simulating = False
        if p.dead:
            dead += 1
            pelvis = None
            try:
                pelvis = mesh.get_socket_location("pelvis")
            except Exception:
                pelvis = mesh.get_world_location()
            u.log(
                "M7P deadped hp=" + str(p.health)
                + " ragdoll=" + str(p.get_editor_property("ragdoll"))
                + " sim=" + str(simulating)
                + " speed=" + str(round(p.get_velocity().length(), 1))
                + " loc=" + str(p.get_actor_location())
                + " pelvis=" + str(pelvis)
                + " mode=" + str(p.get_editor_property("character_movement").get_editor_property("movement_mode"))
            )
        elif p.get_velocity().length() > 20:
            walk += 1
    u.log("M7P peds=" + str(len(peds)) + " walk=" + str(walk) + " dead=" + str(dead))

    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    u.log("M7P hostiles=" + str(len(hostiles)))
    for h in hostiles:
        gun = None
        mesh_name = None
        muzzle = None
        try:
            gun = h.gun_mesh
            if gun:
                sm = gun.get_editor_property("static_mesh")
                mesh_name = sm.get_name() if sm else None
                muzzle = gun.get_socket_location("Muzzle")
        except Exception as exc:
            mesh_name = "err " + repr(exc)
        mesh = h.get_editor_property("mesh")
        simulating = False
        try:
            simulating = mesh.is_simulating_physics()
        except Exception:
            simulating = False
        u.log(
            "M7P hostile hp=" + str(h.health)
            + " dead=" + str(h.dead)
            + " ragdoll=" + str(h.get_editor_property("ragdoll"))
            + " sim=" + str(simulating)
            + " armed=" + str(h.armed)
            + " ammo=" + str(h.loaded_ammo)
            + " mesh=" + str(mesh_name)
            + " muzzle=" + str(muzzle)
            + " loc=" + str(h.get_actor_location())
            + " speed=" + str(round(h.get_velocity().length(), 1))
        )

    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    if fx and char:
        gun = char.gun_mesh
        muzzle = gun.get_socket_location("Muzzle") if gun else None
        for actor in fx:
            dist = (actor.get_actor_location() - muzzle).length() if muzzle else -1
            u.log("M7P fx loc=" + str(actor.get_actor_location()) + " muzzle_dist=" + str(round(dist, 1)))
    u.log("M7P fx=" + str(len(fx)))

    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    silver = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C"))
    u.log("M7P cars=" + str(len(cars)) + " silver=" + str(len(silver)))
    u.log("M7P done")
