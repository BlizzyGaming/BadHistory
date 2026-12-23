"""Keep player left-hand IK locked to the weapon LeftGrip using current Control Rig transforms."""
import unreal as u

STATE = {"ticks": 0, "handle": None}

def log(msg):
    u.log("M7TK " + str(msg))

def find_rig():
    for obj in u.ObjectIterator(u.ControlRig):
        if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
            return obj
    return None

def on_tick(delta):
    STATE["ticks"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    if not pawn:
        return
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    rig = find_rig()
    if not (mesh and gun and rig):
        return
    slot = pawn.get_editor_property("weapon_slot")
    holstered = pawn.get_editor_property("holstered")
    reloading = pawn.get_editor_property("reloading")
    weight = 0.0
    if slot > 0 and (not holstered) and (not reloading) and gun.is_visible():
        try:
            weight = float(pawn.get_editor_property("left_hand_ik"))
        except Exception:
            weight = 1.0 if slot > 2 else 0.55
    rig.set_variable_from_string("LeftHandWeight", str(weight))
    if weight > 0.01:
        left_grip = gun.get_socket_location("LeftGrip")
        local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), left_grip)
        hier = rig.get_hierarchy()
        key = u.RigElementKey()
        key.set_editor_property("type", u.RigElementType.CONTROL)
        key.set_editor_property("name", "LeftHandGoal")
        xf = u.Transform()
        xf.set_editor_property("translation", local)
        xf.set_editor_property("scale3d", u.Vector(1.0, 1.0, 1.0))
        hier.set_global_transform(key, xf, False)
    if STATE["ticks"] in (8, 20, 40):
        dist = (gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()
        log("tick=" + str(STATE["ticks"]) + " slot=" + str(slot) + " weight=" + str(weight) + " LeftGrip-to-hand_l=" + str(dist) + " hand_l=" + str(mesh.get_socket_location("hand_l")) + " LeftGrip=" + str(gun.get_socket_location("LeftGrip")))
    if STATE["ticks"] >= 45 and STATE["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(STATE["handle"])
        except Exception:
            pass
        STATE["handle"] = None
        log("stopped")

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed handle=" + str(STATE["handle"]))
