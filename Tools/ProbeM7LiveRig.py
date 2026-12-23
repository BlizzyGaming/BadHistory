"""Probe live player Control Rig and current weapon hold distances."""
import unreal as u

def log(msg):
    u.log("M7LR " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
log("world=" + str(world))
if not world:
    raise RuntimeError("no pie")

pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn.get_name() if pawn else None))
mesh = pawn.get_editor_property("mesh")
log("mesh=" + str(mesh))

for meth in ["get_default_animating_rig", "get_anim_instance"]:
    try:
        val = getattr(mesh, meth)()
        log(meth + "=" + str(val))
    except Exception as exc:
        log(meth + " fail " + repr(exc)[:140])

try:
    log("default_animating_rig_override=" + str(mesh.get_editor_property("default_animating_rig_override")))
except Exception as exc:
    log("override fail " + repr(exc)[:80])

rig = None
try:
    rig = mesh.get_default_animating_rig()
except Exception:
    pass
if rig:
    log("rig class=" + rig.get_class().get_name())
    log("rig methods=" + ",".join([n for n in dir(rig) if "control" in n.lower() or "variable" in n.lower() or "set_" in n.lower()][:50]))
    for meth in ["get_hierarchy", "get_control_value", "set_control_value", "find_control"]:
        log("has " + meth + "=" + str(hasattr(rig, meth)))
    try:
        hier = rig.get_hierarchy()
        log("hier=" + str(hier))
        keys = hier.get_all_keys()
        for k in keys:
            if "Left" in str(k.name) or "hand" in str(k.name).lower():
                log(" key " + str(k.type) + " " + str(k.name))
    except Exception as exc:
        log("hier fail " + repr(exc)[:140])
    for name in ["left_hand_weight", "LeftHandWeight", "should_do_ik_trace"]:
        try:
            log("rig." + name + "=" + str(rig.get_editor_property(name)))
        except Exception as exc:
            log("rig." + name + " fail " + repr(exc)[:80])

inst = mesh.get_anim_instance()
log("inst=" + str(inst) + " class=" + (inst.get_class().get_name() if inst else None))
if inst:
    log("inst rig methods=" + ",".join([n for n in dir(inst) if "rig" in n.lower() or "control" in n.lower()]))

# Components that might be ControlRig
try:
    comps = pawn.get_components_by_class(u.ControlRigComponent)
    log("rig comps=" + str(len(comps)))
except Exception as exc:
    log("rig comps fail " + repr(exc)[:80])

gun = pawn.get_editor_property("gun_mesh")
log("slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")))
if gun and mesh:
    log("LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
    log("gun vis=" + str(gun.is_visible()))
log("done")
