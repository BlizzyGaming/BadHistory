"""Duplicate FootIK and add a left-hand TwoBoneIK solve for weapon holding."""
import unreal as u

def log(msg):
    u.log("M7WR " + str(msg))

a = u.EditorAssetLibrary
src = "/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK"
dst = "/Game/Combat/Rigs/CR_WeaponHold"
if a.does_asset_exist(dst):
    a.delete_asset(dst)
ok = a.duplicate_asset(src, dst)
log("dup=" + str(ok))
rig = a.load_asset(dst)
if not rig:
    raise RuntimeError("duplicate failed")

hctrl = rig.get_hierarchy_controller()
ctrl = rig.get_controller()
graph = ctrl.get_graph()

# Public inputs used by the AnimBP.
try:
    log("add loc var")
except Exception:
    pass

# Add a transform control the AnimBP can drive.
settings = u.RigControlSettings()
try:
    settings.set_editor_property("control_type", u.RigControlType.EULER_TRANSFORM)
except Exception as exc:
    log("control type fail " + repr(exc))
parent = u.RigElementKey()
value = u.RigControlValue()
try:
    key = hctrl.add_control("LeftHandGoal", parent, settings, value, True, False)
    log("add control=" + str(key))
except Exception as exc:
    log("add control fail " + repr(exc))

# Add TwoBoneIK unit.
node = None
for path in [
    "/Script/ControlRig.RigUnit_TwoBoneIKSimplePerItem",
    "/Script/ControlRig.RigUnit_TwoBoneIKSimple",
    "/Script/ControlRig.RigUnit_TwoBoneIKSimpleVectors",
]:
    try:
        node = ctrl.add_unit_node_from_struct_path(path, "Execute", [620.0, 420.0], "LeftHandIK", True, False)
        log("unit " + path + "=" + str(node))
        if node:
            break
    except Exception as exc:
        log("unit " + path + " fail " + repr(exc)[:180])
if not node:
    raise RuntimeError("no TwoBoneIK unit")

# Log pins
try:
    pins = node.get_pins()
    for p in pins:
        log(" pin " + p.get_name() + " path=" + str(p.get_pin_path()) if hasattr(p, "get_pin_path") else " pin " + p.get_name())
except Exception as exc:
    log("pins fail " + repr(exc))
    log("node dir=" + ",".join([n for n in dir(node) if "pin" in n.lower()]))

# Find a late execute output to chain from.
exec_out = None
for n in graph.get_nodes():
    log("graph node " + n.get_name())
    try:
        for p in n.get_pins():
            pname = p.get_name()
            if pname in ("ExecuteContext", "Execute", "Completed"):
                log("  exec pin " + n.get_name() + "." + pname)
    except Exception:
        pass

a.save_loaded_asset(rig, False)
log("saved")
log("done")
