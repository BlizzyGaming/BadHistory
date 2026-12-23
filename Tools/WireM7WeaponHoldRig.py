"""Wire left-hand TwoBoneIK on CR_WeaponHold and inspect ABP Control Rig pins."""
import unreal as u

def log(msg):
    u.log("M7WW " + str(msg))

a = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()

# Dump all execute links so we can chain after the last foot-IK node.
for n in graph.get_nodes():
    try:
        for p in n.get_pins():
            pname = p.get_name()
            if pname in ("ExecutePin", "ExecuteContext", "Completed", "A", "B", "C", "D", "E"):
                links = []
                try:
                    for lp in p.get_linked_target_pins():
                        links.append(lp.get_pin_path())
                except Exception:
                    pass
                if links or pname in ("ExecutePin", "ExecuteContext"):
                    log("exec " + n.get_name() + "." + pname + " -> " + ",".join(links))
    except Exception:
        pass

# Make LeftHandGoal animatable / public if possible.
hctrl = rig.get_hierarchy_controller()
hier = rig.get_hierarchy()
try:
    key = u.RigElementKey()
    key.set_editor_property("type", u.RigElementType.CONTROL)
    key.set_editor_property("name", "LeftHandGoal")
    settings = hier.get_control_settings(key) if hasattr(hier, "get_control_settings") else None
    log("goal settings=" + str(settings)[:300])
    if settings:
        try:
            settings.set_editor_property("animation_type", u.RigControlAnimationType.ANIMATION_CONTROL)
            log("set animation_type")
        except Exception as exc:
            log("animation_type fail " + repr(exc)[:120])
        try:
            hctrl.set_control_settings(key, settings, True)
            log("applied settings")
        except Exception as exc:
            log("set settings fail " + repr(exc)[:120])
except Exception as exc:
    log("goal settings fail " + repr(exc)[:160])

# Add GetTransform for LeftHandGoal.
get_node = None
for path in [
    "/Script/ControlRig.RigUnit_GetTransform",
    "/Script/ControlRig.RigUnit_GetTransformItemArray",
]:
    try:
        get_node = ctrl.add_unit_node_from_struct_path(path, "ExecutePin", [320.0, 420.0], "GetLeftHandGoal", True, False)
        log("get unit " + path + "=" + str(get_node))
        if get_node:
            break
    except Exception as exc:
        log("get unit " + path + " fail " + repr(exc)[:160])

if get_node:
    for p in get_node.get_pins():
        log(" get pin " + p.get_name() + " def=" + str(p.get_default_value())[:80])

def setdef(path, value):
    try:
        ok = ctrl.set_pin_default_value(path, value, True, True, False, False, True)
        log("set " + path + "=" + value + " -> " + str(ok))
    except Exception as exc:
        log("set " + path + " fail " + repr(exc)[:160])

setdef("LeftHandIK.ItemA", '(Type=Bone,Name="upperarm_l")')
setdef("LeftHandIK.ItemB", '(Type=Bone,Name="lowerarm_l")')
setdef("LeftHandIK.EffectorItem", '(Type=Bone,Name="hand_l")')
setdef("LeftHandIK.PrimaryAxis", "(X=1.000000,Y=0.000000,Z=0.000000)")
setdef("LeftHandIK.SecondaryAxis", "(X=0.000000,Y=1.000000,Z=0.000000)")
setdef("LeftHandIK.PoleVector", "(X=-1.000000,Y=0.000000,Z=0.000000)")
setdef("LeftHandIK.PoleVectorKind", "Direction")
setdef("LeftHandIK.Weight", "0.000000")
setdef("LeftHandIK.bEnableStretch", "False")

if get_node:
    setdef("GetLeftHandGoal.Item", '(Type=Control,Name="LeftHandGoal")')
    setdef("GetLeftHandGoal.Space", "GlobalSpace")
    setdef("GetLeftHandGoal.bInitial", "False")

def link(src, dst):
    try:
        ok = ctrl.add_link(src, dst, True, False)
        log("link " + src + " -> " + dst + " = " + str(ok))
    except Exception as exc:
        log("link " + src + " -> " + dst + " fail " + repr(exc)[:180])

if get_node:
    link("GetLeftHandGoal.Transform", "LeftHandIK.Effector")

# Chain after PBIK if that is the last pose solve. If PBIK already has an outgoing execute, append after that target.
pbik_out = []
for n in graph.get_nodes():
    if n.get_name() == "PBIK":
        for p in n.get_pins():
            if p.get_name() == "ExecutePin":
                try:
                    for lp in p.get_linked_target_pins():
                        pbik_out.append(lp.get_pin_path())
                except Exception:
                    pass
log("pbik out=" + ",".join(pbik_out))
if pbik_out:
    # Insert after the current PBIK target by linking LeftHandIK after that node if it is execute.
    last = pbik_out[0]
    link(last, "LeftHandIK.ExecutePin")
else:
    link("PBIK.ExecutePin", "LeftHandIK.ExecutePin")

# Compile rig
try:
    bel.compile_blueprint(rig)
    log("rig compiled")
except Exception as exc:
    log("rig compile fail " + repr(exc)[:160])
a.save_loaded_asset(rig, False)

# Assign CR_WeaponHold on ABP Control Rig node.
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
try:
    d = inner.to_dict()
    for k, v in d.items():
        log("inner." + str(k) + "=" + str(v)[:240])
except Exception as exc:
    log("inner dict fail " + repr(exc))

assigned = False
for prop, val in [
    ("control_rig_class", rig.generated_class()),
    ("default_control_rig_class", rig.generated_class()),
]:
    try:
        inner.set_editor_property(prop, val)
        log("set inner." + prop)
        assigned = True
    except Exception as exc:
        log("set inner." + prop + " fail " + repr(exc)[:140])

# Also try node-level properties
for prop in ["control_rig_class", "node"]:
    try:
        log("cr." + prop + "=" + str(cr.get_editor_property(prop))[:200])
    except Exception as exc:
        log("cr." + prop + " fail " + repr(exc)[:100])

try:
    cr.set_editor_property("node", inner)
    log("wrote node back")
except Exception as exc:
    log("write node fail " + repr(exc)[:120])

try:
    bel.compile_blueprint(abp)
    log("abp compiled")
except Exception as exc:
    log("abp compile fail " + repr(exc)[:160])
a.save_loaded_asset(abp, False)

# Relist pins
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
pins = bel.list_all_pins(cr)
log("abp cr pins=" + str(len(pins)))
for p in pins:
    try:
        log(" pin name=" + str(p.get_pin_name()) + " dir=" + str(p.get_pin_direction()) + " type=" + str(p.get_pin_type_display_string()) + " val=" + str(p.get_pin_value())[:80])
    except Exception as exc:
        log(" pin dump fail " + repr(exc)[:80])

inner = cr.get_editor_property("node")
try:
    d = inner.to_dict()
    for k, v in d.items():
        log("after." + str(k) + "=" + str(v)[:240])
except Exception as exc:
    log("after dict fail " + repr(exc))

log("assigned=" + str(assigned))
log("done")
