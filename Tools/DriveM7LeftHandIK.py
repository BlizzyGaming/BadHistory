"""Drive live player left-hand IK toward the equipped weapon LeftGrip socket."""
import unreal as u

def log(msg):
    u.log("M7DI " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("no pie")
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")

# Equip shotgun if unarmed
slot = pawn.get_editor_property("weapon_slot")
holstered = pawn.get_editor_property("holstered")
log("pre slot=" + str(slot) + " holstered=" + str(holstered))
if slot != 3 or holstered:
    try:
        pawn.call_method("SelectWeapon", (3,))
        log("SelectWeapon 3")
    except Exception as exc:
        log("SelectWeapon fail " + repr(exc)[:140])
        u.SystemLibrary.execute_console_command(world, "Input.+key Four true", None)

rig = None
for obj in u.ObjectIterator(u.ControlRig):
    path = obj.get_path_name()
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in path:
        rig = obj
        break
log("rig=" + str(rig.get_path_name() if rig else None))
if not rig:
    raise RuntimeError("no live weapon hold rig")

log("set_variable doc=" + str(rig.set_variable_from_string.__doc__)[:300])
log("vars=" + str(rig.get_script_accessible_variables())[:400])
try:
    log("weight before=" + str(rig.get_variable_as_string("LeftHandWeight")))
except Exception as exc:
    log("weight before fail " + repr(exc)[:120])

try:
    ok = rig.set_variable_from_string("LeftHandWeight", "1.0")
    log("set weight=" + str(ok) + " now=" + str(rig.get_variable_as_string("LeftHandWeight")))
except Exception as exc:
    log("set weight fail " + repr(exc)[:140])

hier = rig.get_hierarchy()
log("hier methods=" + ",".join([n for n in dir(hier) if "control" in n.lower() or "transform" in n.lower() or "global" in n.lower()][:40]))

gun = pawn.get_editor_property("gun_mesh")
left_grip = gun.get_socket_location("LeftGrip")
hand_l = mesh.get_socket_location("hand_l")
log("before LeftGrip-to-hand_l=" + str((left_grip - hand_l).length()))
log("LeftGrip=" + str(left_grip) + " hand_l=" + str(hand_l))

# Convert world LeftGrip into mesh component space for Control Rig global space.
try:
    local = mesh.transform_to_bone_space("root", left_grip, u.Rotator(0.0, 0.0, 0.0))
    log("root space=" + str(local))
except Exception as exc:
    log("root space fail " + repr(exc)[:120])

comp = mesh.get_world_transform().inverse_transform_location(left_grip) if hasattr(mesh.get_world_transform(), "inverse_transform_location") else None
try:
    xf = mesh.get_socket_transform("root", u.RelativeTransformSpace.RTS_WORLD)
    log("root xf=" + str(xf))
except Exception as exc:
    log("root xf fail " + repr(exc)[:80])

# Mesh component space
try:
    mesh_xf = mesh.get_world_transform()
    local_loc = u.MathLibrary.inverse_transform_location(mesh_xf, left_grip)
    log("comp space=" + str(local_loc))
except Exception as exc:
    log("comp space fail " + repr(exc)[:140])
    local_loc = left_grip

key = u.RigElementKey()
key.set_editor_property("type", u.RigElementType.CONTROL)
key.set_editor_property("name", "LeftHandGoal")

# Try several setters
set_ok = False
try:
    xf = u.Transform()
    xf.set_editor_property("translation", local_loc)
    log("made xf")
except Exception as exc:
    log("xf fail " + repr(exc)[:80])
    xf = None

for meth in ["set_control_global_transform", "set_global_transform", "set_transform"]:
    if hasattr(hier, meth) and xf is not None:
        try:
            getattr(hier, meth)(key, xf, True)
            log(meth + " ok")
            set_ok = True
            break
        except Exception as exc:
            log(meth + " fail " + repr(exc)[:160])
            try:
                getattr(hier, meth)(key, xf)
                log(meth + " ok2")
                set_ok = True
                break
            except Exception as exc2:
                log(meth + " fail2 " + repr(exc2)[:160])

try:
    handle = rig.create_transformable_control_handle("LeftHandGoal")
    log("handle=" + str(handle))
    log("handle methods=" + ",".join([n for n in dir(handle) if not n.startswith("_")][:30]))
except Exception as exc:
    log("handle fail " + repr(exc)[:140])

log("set_ok=" + str(set_ok))
log("after sample LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
log("done")
