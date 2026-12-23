"""Compare Blueprint IK result with a short Python slate driver, and list live rigs."""
import unreal as u

STATE = {"n": 0, "handle": None}

def log(msg):
    u.log("M7GD " + str(msg))

def find_hold():
    for obj in u.ObjectIterator(u.ControlRig):
        if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
            return obj
    return None

def sample(tag):
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    dist = (gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()
    log(tag + " slot=" + str(pawn.get_editor_property("weapon_slot")) + " aiming=" + str(pawn.get_editor_property("aiming")) + " dist=" + str(dist))
    log(tag + " hand_l=" + str(mesh.get_socket_location("hand_l")) + " LeftGrip=" + str(gun.get_socket_location("LeftGrip")))
    rigs = []
    for obj in u.ObjectIterator(u.ControlRig):
        path = obj.get_path_name()
        if "BP_ThirdPersonCharacter_C_0.CharacterMesh0" in path:
            rigs.append(path)
    log(tag + " rigs=" + " | ".join(rigs))
    rig = find_hold()
    if rig:
        log(tag + " weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
        hier = rig.get_hierarchy()
        key = u.RigElementKey()
        key.set_editor_property("type", u.RigElementType.CONTROL)
        key.set_editor_property("name", "LeftHandGoal")
        log(tag + " goal=" + str(hier.get_global_transform(key, False)))
        bkey = u.RigElementKey()
        bkey.set_editor_property("type", u.RigElementType.BONE)
        bkey.set_editor_property("name", "hand_l")
        log(tag + " rig hand_l=" + str(hier.get_global_transform(bkey, False)))

def drive():
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    rig = find_hold()
    if not (mesh and gun and rig and gun.is_visible()):
        return
    rig.set_variable_from_string("LeftHandWeight", "1.0")
    local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), gun.get_socket_location("LeftGrip"))
    hier = rig.get_hierarchy()
    key = u.RigElementKey()
    key.set_editor_property("type", u.RigElementType.CONTROL)
    key.set_editor_property("name", "LeftHandGoal")
    xf = u.Transform()
    xf.set_editor_property("translation", local)
    xf.set_editor_property("scale3d", u.Vector(1.0, 1.0, 1.0))
    hier.set_global_transform(key, xf, False)

def on_tick(_dt):
    STATE["n"] += 1
    if STATE["n"] == 1:
        sample("before")
    if 2 <= STATE["n"] <= 40:
        drive()
    if STATE["n"] in (12, 24, 40):
        sample("py" + str(STATE["n"]))
    if STATE["n"] >= 40 and STATE["handle"] is not None:
        try:
            u.unregister_slate_post_tick_callback(STATE["handle"])
        except Exception:
            pass
        STATE["handle"] = None
        log("done")

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
