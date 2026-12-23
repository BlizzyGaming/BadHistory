"""Finish CR_WeaponHold wiring, assign it to ABP_Unarmed, and list exposed pins."""
import unreal as u

def log(msg):
    u.log("M7FH " + str(msg))

a = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()

log("add_member_variable doc=" + str(rig.add_member_variable.__doc__)[:500])
log("members=" + str(rig.list_member_variable_names()))
log("asset vars=" + str(rig.get_asset_variables())[:500])

# Inspect GetTransform node
get_node = None
for n in graph.get_nodes():
    if n.get_name() == "GetLeftHandGoal3":
        get_node = n
        for p in n.get_pins():
            log(" get pin " + p.get_name() + " def=" + str(p.get_default_value())[:100])

def setdef(path, value):
    try:
        ok = ctrl.set_pin_default_value(path, value, True, True, False, False, True)
        log("set " + path + "=" + value + " -> " + str(ok))
    except Exception as exc:
        log("set " + path + " fail " + repr(exc)[:160])

def link(src, dst):
    try:
        ok = ctrl.add_link(src, dst, True, False)
        log("link " + src + " -> " + dst + " = " + str(ok))
    except Exception as exc:
        log("link " + src + " -> " + dst + " fail " + repr(exc)[:180])

if get_node:
    setdef("GetLeftHandGoal3.Item", '(Type=Control,Name="LeftHandGoal")')
    # Space pin names vary
    for space_pin in ["GetLeftHandGoal3.Space", "GetLeftHandGoal3.TransformSpace"]:
        setdef(space_pin, "GlobalSpace")
    setdef("GetLeftHandGoal3.bInitial", "False")
    # Link whichever transform output exists
    out_name = None
    for p in get_node.get_pins():
        if p.get_direction() == u.RigVMPinDirection.OUTPUT and "Transform" in p.get_name():
            out_name = p.get_name()
    if out_name:
        link("GetLeftHandGoal3." + out_name, "LeftHandIK.Effector")
    else:
        link("GetLeftHandGoal3.Transform", "LeftHandIK.Effector")

# Public weight variable
try:
    names = [str(n) for n in rig.list_member_variable_names()]
except Exception:
    names = []
if "LeftHandWeight" not in names:
    try:
        added = rig.add_member_variable("LeftHandWeight", "float", False, False, "0.0")
        log("add LeftHandWeight=" + str(added))
    except Exception as exc:
        log("add LeftHandWeight fail " + repr(exc)[:200])
        try:
            added = rig.add_member_variable("LeftHandWeight", "double", False, False, "0.0")
            log("add LeftHandWeight double=" + str(added))
        except Exception as exc2:
            log("add LeftHandWeight double fail " + repr(exc2)[:200])

try:
    rig.set_blueprint_variable_instance_editable("LeftHandWeight", True)
    log("weight editable")
except Exception as exc:
    log("weight editable fail " + repr(exc)[:120])

# Getter node for weight
try:
    vnode = ctrl.add_variable_node("LeftHandWeight", "float", None, True, [200.0, 640.0], "GetLeftHandWeight", True, False)
    log("weight getter=" + str(vnode))
except Exception as exc:
    log("weight getter fail " + repr(exc)[:200])
    try:
        vnode = ctrl.add_variable_node_from_object_path("LeftHandWeight", "/Script/CoreUObject.FloatProperty", None, True, [200.0, 640.0], "GetLeftHandWeight", True, False) if hasattr(ctrl, "add_variable_node_from_object_path") else None
        log("weight getter2=" + str(vnode))
    except Exception as exc2:
        log("weight getter2 fail " + repr(exc2)[:200])
        vnode = None

if vnode:
    try:
        for p in vnode.get_pins():
            log(" weight pin " + p.get_name())
            if p.get_direction() == u.RigVMPinDirection.OUTPUT:
                link("GetLeftHandWeight." + p.get_name(), "LeftHandIK.Weight")
    except Exception as exc:
        log("weight pins fail " + repr(exc)[:120])
        link("GetLeftHandWeight.Value", "LeftHandIK.Weight")

try:
    bel.compile_blueprint(rig)
    log("rig compiled")
except Exception as exc:
    log("rig compile fail " + repr(exc)[:160])
a.save_loaded_asset(rig, False)

# Assign via asset reference
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")
log("ref=" + str(ref))
log("ref dir=" + ",".join([n for n in dir(ref) if not n.startswith("_")]))
try:
    log("ref dict=" + str(ref.to_dict()))
except Exception as exc:
    log("ref dict fail " + repr(exc))
try:
    log("ref export=" + str(ref.export_text())[:400])
except Exception as exc:
    log("ref export fail " + repr(exc)[:120])

assigned = False
# Try several assignment shapes
for attempt in range(1):
    try:
        ref.set_editor_property("blueprint", rig)
        assigned = True
        log("set ref.blueprint")
    except Exception as exc:
        log("set ref.blueprint fail " + repr(exc)[:140])
    try:
        ref.set_editor_property("asset", rig)
        assigned = True
        log("set ref.asset")
    except Exception as exc:
        log("set ref.asset fail " + repr(exc)[:140])
    try:
        ref.import_text("/Game/Combat/Rigs/CR_WeaponHold.CR_WeaponHold")
        assigned = True
        log("import path")
    except Exception as exc:
        log("import path fail " + repr(exc)[:140])

try:
    inner.set_editor_property("control_rig_asset_reference", ref)
    log("wrote ref to inner")
except Exception as exc:
    log("write ref fail " + repr(exc)[:160])
try:
    cr.set_editor_property("node", inner)
    log("wrote node")
except Exception as exc:
    log("write node fail " + repr(exc)[:120])

try:
    bel.compile_blueprint(abp)
    log("abp compiled")
except Exception as exc:
    log("abp compile fail " + repr(exc)[:160])
a.save_loaded_asset(abp, False)

cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
try:
    ref = inner.get_editor_property("control_rig_asset_reference")
    log("after ref export=" + str(ref.export_text())[:400])
except Exception as exc:
    log("after ref fail " + repr(exc)[:120])
pins = bel.list_all_pins(cr)
log("abp cr pins=" + str(len(pins)))
for p in pins:
    log(" pin " + str(p.get_pin_name()) + " type=" + str(p.get_pin_type_display_string()) + " val=" + str(p.get_pin_value())[:80])
log("assigned=" + str(assigned))
log("done")
