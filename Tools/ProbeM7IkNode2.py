"""Find the IK Rig asset property on AnimNode_IKRig."""
import unreal as u

def log(msg):
    u.log("M7IN2 " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
node = u.new_object(u.AnimGraphNode_IKRig, anim)
inner = node.get_editor_property("node")
try:
    log("export=" + str(inner.export_text()))
except Exception as exc:
    log("export fail " + repr(exc))
rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/IK_WeaponHands")
for prop in [
    "rig_definition_asset", "RigDefinitionAsset", "ikrig_asset", "IKRigAsset",
    "rig_asset", "definition_asset", "ik_rig_definition", "source_ik_rig",
    "rig_def", "ik_rig_def",
]:
    try:
        inner.set_editor_property(prop, rig)
        log("set " + prop + " ok val=" + str(inner.get_editor_property(prop)))
    except Exception as exc:
        log("set " + prop + " fail")

# Keep node by adding to graph if possible
try:
    anim.call_method("AddNode", (node,))
    log("AddNode ok")
except Exception as exc:
    log("AddNode fail " + repr(exc)[:180])
try:
    nodes = anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig)
    log("count before compile=" + str(len(nodes)))
except Exception as exc:
    log("count fail " + repr(exc))
log("done")
