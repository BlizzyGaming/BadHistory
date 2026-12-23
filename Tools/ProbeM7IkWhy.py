"""Diagnose why live left-hand IK is not moving the hand."""
import unreal as u

def log(msg):
    u.log("M7WY " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
gun = pawn.get_editor_property("gun_mesh")
rig = None
for obj in u.ObjectIterator(u.ControlRig):
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
        rig = obj
        break
log("weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
hier = rig.get_hierarchy()
key = u.RigElementKey()
key.set_editor_property("type", u.RigElementType.CONTROL)
key.set_editor_property("name", "LeftHandGoal")
log("goal=" + str(hier.get_global_transform(key, True)))
log("hand_l=" + str(mesh.get_socket_location("hand_l")))
log("LeftGrip=" + str(gun.get_socket_location("LeftGrip")))
log("LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))

# Bone names
for bone in ["upperarm_l", "lowerarm_l", "hand_l", "clavicle_l", "upperarm_l"]:
    try:
        log("bone " + bone + " idx=" + str(mesh.get_bone_index(bone)) + " loc=" + str(mesh.get_socket_location(bone)))
    except Exception as exc:
        log("bone " + bone + " fail " + repr(exc)[:80])

# Execute links
bp = u.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
if not bp:
    log("bp load none during pie")
else:
    ctrl = bp.get_controller()
    graph = ctrl.get_graph()
    for n in graph.get_nodes():
        if n.get_name() in ("PBIK", "LeftHandIK"):
            for p in n.get_pins():
                if p.get_name() in ("ExecutePin", "Weight", "ItemA", "ItemB", "EffectorItem", "ItemALength", "ItemBLength"):
                    links = []
                    try:
                        for lp in p.get_linked_target_pins():
                            links.append(lp.get_pin_path())
                    except Exception:
                        pass
                    srcs = []
                    try:
                        for lp in p.get_linked_source_pins():
                            srcs.append(lp.get_pin_path())
                    except Exception:
                        pass
                    log(n.get_name() + "." + p.get_name() + " def=" + str(p.get_default_value())[:50] + " out=" + ",".join(links) + " in=" + ",".join(srcs))
log("done")
