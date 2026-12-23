"""Sample Milestone 7 realism PIE state: weapons, shots, FX, health, death."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7T no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    u.log("M7T pawn=" + str(pawn.get_class().get_name() if pawn else None))
    if char:
        gun = None
        try:
            gun = char.gun_mesh
        except Exception as exc:
            u.log("M7T gun err " + repr(exc))
        mesh_name = socket = rel = rot = vis = muzzle = None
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
            "M7T char hp=" + str(char.health)
            + " slot=" + str(char.weapon_slot)
            + " name=" + str(char.weapon_name)
            + " holstered=" + str(char.holstered)
            + " loaded=" + str(char.loaded_ammo)
            + " reserve=" + str(char.reserve_ammo)
            + " aiming=" + str(char.aiming)
            + " dead=" + str(char.dead)
            + " profile=" + str(getattr(char, "handling_profile", None))
            + " pellets=" + str(getattr(char, "pellet_count", None))
        )
        u.log("M7T gun mesh=" + str(mesh_name) + " vis=" + str(vis) + " socket=" + str(socket) + " rel=" + str(rel) + " rot=" + str(rot) + " muzzle=" + str(muzzle))
        loc = char.get_actor_location()
        vel = char.get_velocity()
        u.log("M7T loc=" + str(loc) + " speed=" + str((vel.x ** 2 + vel.y ** 2) ** 0.5))

    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shots = u.GameplayStatics.get_all_actors_of_class(world, shot_cls) if shot_cls else []
    fxs = u.GameplayStatics.get_all_actors_of_class(world, fx_cls) if fx_cls else []
    u.log("M7T shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
    lemon = 0
    for fx in fxs:
        try:
            mesh = fx.flash_mesh
            mat = mesh.get_material(0) if mesh else None
            name = mat.get_name() if mat else None
            if name and "Lemon" in name:
                lemon += 1
            u.log("M7T fx mode=" + str(getattr(fx, "fx_mode", None)) + " mat=" + str(name) + " life=" + str(getattr(fx, "life_left", None)))
        except Exception as exc:
            u.log("M7T fx err " + repr(exc))
    for shot in shots[:6]:
        try:
            flash = shot.flash_mesh
            tracer = shot.tracer_mesh
            fmat = flash.get_material(0).get_name() if flash and flash.get_material(0) else None
            tmat = tracer.get_material(0).get_name() if tracer and tracer.get_material(0) else None
            u.log("M7T shot dmg=" + str(shot.shot_damage) + " impact=" + str(shot.impact_point) + " flash=" + str(fmat) + " tracer=" + str(tmat) + " life=" + str(shot.life_left))
        except Exception as exc:
            u.log("M7T shot err " + repr(exc))
    u.log("M7T lemon=" + str(lemon))

    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
    peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls)) if ped_cls else []
    hosts = list(u.GameplayStatics.get_all_actors_of_class(world, host_cls)) if host_cls else []
    damaged = 0
    dead = 0
    for ped in peds:
        hp = ped.health
        if hp < 60.0:
            damaged += 1
            u.log("M7T ped hurt hp=" + str(hp) + " dead=" + str(ped.dead) + " wounds=" + str(getattr(ped, "wound_count", None)) + " loc=" + str(ped.get_actor_location()))
        if ped.dead:
            dead += 1
            mesh = ped.mesh
            pelvis = mesh.get_socket_location("pelvis") if mesh else None
            u.log("M7T deadped ragdoll=" + str(ped.ragdoll) + " pelvis=" + str(pelvis) + " speed=" + str(ped.get_velocity().length()))
    u.log("M7T peds=" + str(len(peds)) + " hurt=" + str(damaged) + " dead=" + str(dead))
    for host in hosts:
        u.log("M7T hostile hp=" + str(host.health) + " dead=" + str(host.dead) + " armed=" + str(host.armed) + " loc=" + str(host.get_actor_location()))

    dirs = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    for d in dirs:
        u.log("M7T director blood=" + str(d.blood_level) + " debug=" + str(d.debug_damage))

    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    u.log("M7T cars=" + str(len(list(cars))))
    u.log("M7T done")
