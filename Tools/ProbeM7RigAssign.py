"""Probe Control Rig variable APIs, GetTransform method, and ABP rig assignment."""
import unreal as u

def log(msg):
    u.log("M7RA " + str(msg))

a = u.EditorAssetLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
log("ctrl methods=" + ",".join([n for n in dir(ctrl) if not n.startswith("_")]))

# Try adding a public member variable
for meth in ["add_member_variable", "add_local_variable", "add_exposed_pin"]:
    fn = getattr(ctrl, meth, None)
    log(meth + " doc=" + str(getattr(fn, "__doc__", None))[:400])

# Blueprint variable APIs on ControlRigBlueprint
log("rig methods var=" + ",".join([n for n in dir(rig) if "var" in n.lower() or "member" in n.lower() or "public" in n.lower()]))

# GetTransform node with empty method
try:
    node = ctrl.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_GetTransform", "", [200.0, 500.0], "GetLeftHandGoal2", True, False)
    log("get empty method=" + str(node))
    if node:
        for p in node.get_pins():
            log("  pin " + p.get_name())
except Exception as exc:
    log("get empty fail " + repr(exc)[:200])

try:
    node = ctrl.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_GetTransform", "Execute", [200.0, 560.0], "GetLeftHandGoal3", True, False)
    log("get Execute=" + str(node))
except Exception as exc:
    log("get Execute fail " + repr(exc)[:200])

# Variable node
try:
    vnode = ctrl.add_variable_node("LeftHandWeight", "float", True, [180.0, 620.0], "GetLeftHandWeight", True, False) if hasattr(ctrl, "add_variable_node") else None
    log("var node=" + str(vnode))
except Exception as exc:
    log("var node fail " + repr(exc)[:200])
    log("add_variable_node doc=" + str(getattr(ctrl, "add_variable_node", None)))

# ABP control rig assignment properties
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
try:
    d = inner.to_dict()
    log("inner keys=" + ",".join([str(k) for k in d.keys()]))
    for k, v in d.items():
        log(" inner." + str(k) + "=" + str(v)[:300])
except Exception as exc:
    log("inner dict fail " + repr(exc))

for prop in [
    "control_rig_asset_reference",
    "control_rig_asset",
    "rig_class",
    "control_rig",
    "alpha",
]:
    try:
        log("try get " + prop + "=" + str(inner.get_editor_property(prop))[:200])
    except Exception as exc:
        log("try get " + prop + " fail " + repr(exc)[:140])

# Existing FootIK public vars
foot = a.load_asset("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK")
try:
    log("foot new vars=" + str(foot.get_editor_property("new_variables")))
except Exception as exc:
    log("foot new vars fail " + repr(exc)[:120])
try:
    gen = foot.generated_class()
    cdo = u.get_default_object(gen)
    log("foot cdo=" + str(cdo))
    for name in ["should_do_ik_trace", "ShouldDoIKTrace"]:
        try:
            log("foot " + name + "=" + str(cdo.get_editor_property(name)))
        except Exception as exc:
            log("foot " + name + " fail " + repr(exc)[:80])
except Exception as exc:
    log("foot cdo fail " + repr(exc)[:120])

log("done")
