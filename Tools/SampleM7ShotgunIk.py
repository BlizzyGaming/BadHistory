"""Equip the shotgun and sample sockets, left-hand IK weight, and reach."""
import unreal as u

STATE = {"n": 0, "handle": None}

def log(msg):
    u.log("M7SI " + str(msg))

def sample():
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    log("slot=" + str(pawn.get_editor_property("weapon_slot")) + " ik=" + str(pawn.get_editor_property("left_hand_ik")))
    if gun:
        for sock in ["Grip", "LeftGrip", "Muzzle"]:
            try:
                loc = gun.get_socket_location(sock)
                log("sock " + sock + "=" + str(loc))
            except Exception as exc:
                log("sock " + sock + " fail " + repr(exc)[:80])
        log("gun loc=" + str(gun.get_world_location()) + " rot=" + str(gun.get_world_rotation()))
        log("hand_l=" + str(mesh.get_socket_location("hand_l")) + " HandGrip_R=" + str(mesh.get_socket_location("HandGrip_R")))
        log("upperarm_l=" + str(mesh.get_socket_location("upperarm_l")) + " lowerarm_l=" + str(mesh.get_socket_location("lowerarm_l")))
        left = gun.get_socket_location("LeftGrip")
        hand = mesh.get_socket_location("hand_l")
        shoulder = mesh.get_socket_location("upperarm_l")
        elbow = mesh.get_socket_location("lowerarm_l")
        arm = (elbow - shoulder).length() + (hand - elbow).length()
        log("left-to-hand=" + str(round((left - hand).length(), 2)) + " shoulder-to-left=" + str(round((left - shoulder).length(), 2)) + " arm=" + str(round(arm, 2)) + " shoulder-to-hand=" + str(round((hand - shoulder).length(), 2)))
    rig = None
    for obj in u.ObjectIterator(u.ControlRig):
        if "BP_ThirdPersonCharacter" in obj.get_path_name() and "CR_WeaponHold" in obj.get_path_name():
            rig = obj
            break
    if rig:
        log("weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
    else:
        log("no rig")
    log("done")

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    if STATE["n"] == 2:
        pawn.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
        pawn.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
        pawn.call_method("SelectWeapon", (3,))
    if STATE["n"] == 16:
        sample()
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
