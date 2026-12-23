"""Find palette references for AnimGraph IK nodes."""
import unreal as u

def log(msg):
    u.log("M7AR " + str(msg))

bel = u.BlueprintEditorLibrary
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = bel.find_graph(abp, "AnimGraph")
for cls_name in ["AnimGraphNode_Slot", "AnimGraphNode_ControlRig", "AnimGraphNode_Root"]:
    n = anim.get_graph_nodes_of_class(getattr(u, cls_name))[0]
    log(cls_name + " ref=" + str(bel.get_node_reference(n)))

for query in ["AnimGraphNode", "Control Rig", "Slot", "TwoBone", "Fabrik", "ModifyBone", "IKRig", "Weapon"]:
    try:
        refs = bel.find_node_references(anim, query)
        log("query " + query + " count=" + str(len(refs)))
        for item in list(refs)[:25]:
            log("  " + str(item))
    except Exception as exc:
        log("query " + query + " fail " + repr(exc)[:160])

# Try create using ControlRig reference style
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
cr_ref = str(bel.get_node_reference(cr))
log("cr ref=" + cr_ref)
for ref in [
    cr_ref.replace("ControlRig", "IKRig"),
    "AnimGraphNode_IKRig",
    "/Script/IKRigDeveloper.AnimGraphNode_IKRig",
    "IKRig.AnimGraphNode_IKRig",
]:
    try:
        node = bel.create_node_from_reference(anim, ref, u.Vector2D(480.0, 160.0))
        log("create " + ref + "=" + str(node))
    except Exception as exc:
        log("create " + ref + " fail " + repr(exc)[:180])
log("count=" + str(len(anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig))))
log("done")
