"""Probe runtime bone and IK APIs on the live player mesh."""
import unreal as u

def log(msg):
    u.log("M7BI " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    log("no world")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.mesh
    log("mesh methods=" + ",".join([n for n in dir(mesh) if "bone" in n.lower() or "ik" in n.lower() or "socket" in n.lower() or "transform" in n.lower()][:80]))
    anim = mesh.get_anim_instance()
    log("anim methods=" + ",".join([n for n in dir(anim) if "ik" in n.lower() or "bone" in n.lower() or "curve" in n.lower() or "slot" in n.lower()][:80]))
    for bone in ("upperarm_l", "lowerarm_l", "hand_l", "clavicle_l"):
        try:
            log(bone + "=" + str(mesh.get_socket_location(bone)))
        except Exception as exc:
            log(bone + " fail " + repr(exc))
    gun = pawn.gun_mesh
    if gun:
        log("LeftGrip=" + str(gun.get_socket_location("LeftGrip")))
        log("left dist=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
    log("has ControlRigComponent=" + str(hasattr(u, "ControlRigComponent")))
    log("has IKRigComponent=" + str(hasattr(u, "IKRigComponent")))
    log("done")
