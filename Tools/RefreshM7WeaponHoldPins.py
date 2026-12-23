"""Add LeftHandWeight getter, refresh ABP Control Rig pins, and dump compile status."""
import unreal as u

def log(msg):
    u.log("M7RP " + str(msg))

a = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()

# Correct add_variable_node signature
vnode = None
try:
    vnode = ctrl.add_variable_node("LeftHandWeight", "float", None, True, "0.0", u.Vector2D(200.0, 640.0), "GetLeftHandWeight", True, False)
    log("getter=" + str(vnode))
except Exception as exc:
    log("getter fail " + repr(exc)[:200])

if vnode:
    for p in vnode.get_pins():
        log(" weight pin " + p.get_name() + " dir=" + str(p.get_direction()))
    for src in ["GetLeftHandWeight.Value", "GetLeftHandWeight.LeftHandWeight"]:
        try:
            ok = ctrl.add_link(src, "LeftHandIK.Weight", True, False)
            log("link " + src + "=" + str(ok))
            if ok:
                break
        except Exception as exc:
            log("link " + src + " fail " + repr(exc)[:140])

try:
    bel.compile_blueprint(rig)
    log("rig compiled status=" + str(rig.get_editor_property("status") if hasattr(rig, "get_editor_property") else ""))
except Exception as exc:
    log("rig compile fail " + repr(exc)[:160])
a.save_loaded_asset(rig, False)

abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]

for meth in ["reconstruct_node", "reallocate_pins_during_reconstruction", "allocate_default_pins", "refresh"]:
    try:
        cr.call_method(meth, ())
        log("cr " + meth + " ok")
    except Exception as exc:
        log("cr " + meth + " fail " + repr(exc)[:140])

try:
    bel.compile_blueprint(abp)
    log("abp compiled")
except Exception as exc:
    log("abp compile fail " + repr(exc)[:160])
a.save_loaded_asset(abp, False)

cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")
log("ref " + str(ref.export_text())[:300])
pins = bel.list_all_pins(cr)
log("pins=" + str(len(pins)))
for p in pins:
    log(" pin " + str(p.get_pin_name()) + " type=" + str(p.get_pin_type_display_string()) + " val=" + str(p.get_pin_value())[:100])

# Rig graph leftover
graph = ctrl.get_graph()
for n in graph.get_nodes():
    if "LeftHand" in n.get_name() or "GetLeft" in n.get_name():
        log("node " + n.get_name())
        for p in n.get_pins():
            links = []
            try:
                for lp in p.get_linked_target_pins():
                    links.append(lp.get_pin_path())
            except Exception:
                pass
            log("  " + p.get_name() + " def=" + str(p.get_default_value())[:70] + " links=" + ",".join(links))
log("done")
