"""Sample shotgun hold and left-hand distance after IK drive."""
import unreal as u

def log(msg):
    u.log("M7IA " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
gun = pawn.get_editor_property("gun_mesh")
log("slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " aiming=" + str(pawn.get_editor_property("aiming")))
log("gun vis=" + str(gun.is_visible()) + " mesh=" + str(gun.static_mesh.get_name() if gun.static_mesh else None))
log("gun world=" + str(gun.get_world_location()) + " rot=" + str(gun.get_world_rotation()))
log("hand_r=" + str(mesh.get_socket_location("hand_r")) + " HandGrip_R=" + str(mesh.get_socket_location("HandGrip_R")))
log("hand_l=" + str(mesh.get_socket_location("hand_l")))
log("Grip=" + str(gun.get_socket_location("Grip")) + " LeftGrip=" + str(gun.get_socket_location("LeftGrip")) + " Muzzle=" + str(gun.get_socket_location("Muzzle")))
log("Grip-to-HandGrip_R=" + str((gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length()))
log("LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
log("gun-to-hand_r=" + str((gun.get_world_location() - mesh.get_socket_location("hand_r")).length()))

rig = None
for obj in u.ObjectIterator(u.ControlRig):
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
        rig = obj
        break
if rig:
    log("weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
    hier = rig.get_hierarchy()
    key = u.RigElementKey()
    key.set_editor_property("type", u.RigElementType.CONTROL)
    key.set_editor_property("name", "LeftHandGoal")
    try:
        log("goal global=" + str(hier.get_global_transform(key, True)))
    except Exception as exc:
        log("goal fail " + repr(exc)[:120])
        try:
            log("goal global2=" + str(hier.get_global_transform(key)))
        except Exception as exc2:
            log("goal fail2 " + repr(exc2)[:120])
    try:
        log("controls=" + str(rig.get_sorted_controls())[:300])
    except Exception as exc:
        log("controls fail " + repr(exc)[:80])

# Blueprint-callable?
log("find_control_rigs=" + str(hasattr(u.ControlRig, "find_control_rigs")))
try:
    found = u.ControlRig.find_control_rigs(mesh, u.ControlRig)
    log("found rigs=" + str(found))
except Exception as exc:
    log("find fail " + repr(exc)[:160])
    try:
        found = rig.find_control_rigs(mesh, u.ControlRig)
        log("found2=" + str(found))
    except Exception as exc2:
        log("find2 fail " + repr(exc2)[:160])
log("done")
