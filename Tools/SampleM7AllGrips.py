"""Equip each firearm and sample grip, left-hand distance, and IK weight."""
import unreal as u

STATE = {"step": 0, "handle": None, "wait": 0}

def log(msg):
    u.log("M7AG " + str(msg))

def sample(pawn, label):
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    slot = pawn.get_editor_property("weapon_slot")
    holstered = pawn.get_editor_property("holstered")
    log(label + " slot=" + str(slot) + " holstered=" + str(holstered) + " vis=" + str(gun.is_visible() if gun else None))
    if gun and mesh and gun.is_visible():
        log(label + " Grip-to-HandGrip_R=" + str((gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length()))
        log(label + " LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
        log(label + " gun-to-hand_r=" + str((gun.get_world_location() - mesh.get_socket_location("hand_r")).length()))
        log(label + " gun fwd dot=" + str(gun.get_forward_vector().dot(pawn.get_actor_forward_vector())))
    rig = None
    for obj in u.ObjectIterator(u.ControlRig):
        if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
            rig = obj
            break
    if rig:
        log(label + " weight=" + str(rig.get_variable_as_string("LeftHandWeight")))

def on_tick(delta):
    STATE["wait"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    if not pawn:
        return
    if STATE["step"] == 0 and STATE["wait"] >= 8:
        sample(pawn, "unarmed")
        pawn.call_method("SelectWeapon", (1,))
        STATE["step"] = 1
        STATE["wait"] = 0
    elif STATE["step"] == 1 and STATE["wait"] >= 12:
        sample(pawn, "m1911")
        pawn.call_method("SelectWeapon", (2,))
        STATE["step"] = 2
        STATE["wait"] = 0
    elif STATE["step"] == 2 and STATE["wait"] >= 12:
        sample(pawn, "revolver")
        pawn.call_method("SelectWeapon", (3,))
        STATE["step"] = 3
        STATE["wait"] = 0
    elif STATE["step"] == 3 and STATE["wait"] >= 12:
        sample(pawn, "shotgun")
        pawn.call_method("SelectWeapon", (4,))
        STATE["step"] = 4
        STATE["wait"] = 0
    elif STATE["step"] == 4 and STATE["wait"] >= 12:
        sample(pawn, "rifle")
        STATE["step"] = 5
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None
        log("done")

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
