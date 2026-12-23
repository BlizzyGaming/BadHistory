"""Try adding an IK Rig node to the AnimGraph node list and inspect ControlRigComponent."""
import unreal as u

def log(msg):
    u.log("M7AN " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = u.BlueprintEditorLibrary.find_graph(abp, "AnimGraph")
node = u.new_object(u.AnimGraphNode_IKRig, anim)
inner = node.get_editor_property("node")
inner.set_editor_property("rig_definition_asset", u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/IK_WeaponHands"))
node.set_editor_property("node", inner)
try:
    node.call_method("AllocateDefaultPins", ())
    log("AllocateDefaultPins ok")
except Exception as exc:
    log("AllocateDefaultPins fail " + repr(exc)[:160])
try:
    node.allocate_default_pins()
    log("allocate_default_pins ok")
except Exception as exc:
    log("allocate_default_pins fail " + repr(exc)[:120])

# Try writing nodes array
try:
    nodes = anim.get_editor_property("nodes")
    log("nodes readable=" + str(len(nodes)))
except Exception as exc:
    log("nodes read fail " + repr(exc)[:160])
    nodes = None
if nodes is not None:
    try:
        nodes.append(node)
        anim.set_editor_property("nodes", nodes)
        log("nodes append ok")
    except Exception as exc:
        log("nodes append fail " + repr(exc)[:160])

log("count=" + str(len(anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig))))

# ControlRigComponent
crc = u.get_default_object(u.ControlRigComponent)
log("crc dir=" + ",".join([n for n in dir(crc) if "rig" in n.lower() or "map" in n.lower() or "mode" in n.lower()]))
for prop in ["control_rig_class", "control_rig_asset_reference", "mapped_elements"]:
    try:
        log("crc." + prop + "=" + str(crc.get_editor_property(prop)))
    except Exception as exc:
        log("crc." + prop + " fail " + repr(exc)[:140])
log("done")
