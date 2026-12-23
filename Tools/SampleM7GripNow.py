"""Sample live weapon transforms, sockets, hold montage, and nearby actors."""
import unreal as u

def log(msg):
    u.log("M7GS " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    log("no game world")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    log("pawn=" + str(pawn.get_name() if pawn else None))
    if pawn:
        loc = pawn.get_actor_location()
        rot = pawn.get_actor_rotation()
        fwd = pawn.get_actor_forward_vector()
        log("pawn loc=" + str(loc) + " rot=" + str(rot) + " fwd=" + str(fwd))
        for name in ("weapon_slot", "holstered", "aiming", "loaded_ammo", "handling_profile", "grip_x", "grip_y", "grip_z"):
            try:
                log(name + "=" + str(pawn.get_editor_property(name)))
            except Exception as exc:
                log(name + " fail " + repr(exc))
        mesh = pawn.get_editor_property("mesh")
        gun = None
        try:
            gun = pawn.get_editor_property("gun_mesh")
        except Exception as exc:
            log("gun fail " + repr(exc))
        if mesh:
            hand = mesh.get_socket_location("hand_r")
            grip = mesh.get_socket_location("HandGrip_R")
            left = mesh.get_socket_location("hand_l")
            log("hand_r=" + str(hand) + " HandGrip_R=" + str(grip) + " hand_l=" + str(left))
            try:
                log("HandGrip_R rot=" + str(mesh.get_socket_rotation("HandGrip_R")))
                log("hand_r rot=" + str(mesh.get_socket_rotation("hand_r")))
            except Exception as exc:
                log("socket rot fail " + repr(exc))
            anim = mesh.get_anim_instance()
            if anim:
                try:
                    log("montage=" + str(anim.is_any_montage_playing()) + " current=" + str(anim.get_current_active_montage()))
                except Exception as exc:
                    log("montage fail " + repr(exc))
        if gun:
            log("gun vis=" + str(gun.is_visible()) + " mesh=" + str(gun.static_mesh.get_name() if gun.static_mesh else None))
            log("gun world=" + str(gun.get_world_location()) + " rot=" + str(gun.get_world_rotation()))
            try:
                log("gun rel loc=" + str(gun.get_editor_property("relative_location")) + " relrot=" + str(gun.get_editor_property("relative_rotation")))
            except Exception as exc:
                log("gun rel fail " + repr(exc))
            gun_fwd = gun.get_forward_vector()
            log("gun fwd=" + str(gun_fwd) + " dot actor=" + str(gun_fwd.dot(fwd)))
            for sock in ("Muzzle", "Grip", "LeftGrip"):
                try:
                    slog = gun.get_socket_location(sock)
                    log("gun sock " + sock + "=" + str(slog) + " exists=" + str(gun.does_socket_exist(sock)))
                except Exception as exc:
                    log("gun sock " + sock + " fail " + repr(exc))
            if mesh:
                dist_hand = (gun.get_world_location() - mesh.get_socket_location("hand_r")).length()
                log("gun-to-hand_r=" + str(dist_hand))
                try:
                    dist_left = (gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()
                    log("LeftGrip-to-hand_l=" + str(dist_left))
                    dist_muzzle_hand = (gun.get_socket_location("Muzzle") - mesh.get_socket_location("hand_r")).length()
                    log("Muzzle-to-hand_r=" + str(dist_muzzle_hand))
                except Exception as exc:
                    log("left dist fail " + repr(exc))

    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    fxs = u.GameplayStatics.get_all_actors_of_class(world, fx_cls) if fx_cls else []
    shots = u.GameplayStatics.get_all_actors_of_class(world, shot_cls) if shot_cls else []
    log("fx=" + str(len(fxs)) + " shots=" + str(len(shots)))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    log("peds=" + str(len(peds)) + " hostiles=" + str(len(hostiles)) + " cars=" + str(len(cars)))
    log("done")
