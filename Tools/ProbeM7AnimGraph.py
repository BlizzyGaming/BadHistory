"""Inspect ABP_Unarmed animation graphs and available IK node types."""
import unreal as u

def log(msg):
    u.log("M7AG " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("abp=" + str(abp))
try:
    graphs = abp.get_animation_graphs()
    log("anim graphs=" + str(len(graphs)))
    for g in graphs:
        log("graph " + g.get_name() + " class=" + g.get_class().get_name())
        try:
            nodes = g.get_editor_property("nodes")
            log(" nodes=" + str(len(nodes)))
            for n in nodes:
                log("  node " + n.get_class().get_name() + " " + n.get_name())
        except Exception as exc:
            log(" nodes fail " + repr(exc))
except Exception as exc:
    log("get_animation_graphs fail " + repr(exc))

for name in [
    "AnimGraphNode_TwoBoneIK",
    "AnimGraphNode_Fabrik",
    "AnimGraphNode_CCDIK",
    "AnimGraphNode_ModifyBone",
    "AnimGraphNode_HandIKRetargeting",
    "AnimGraphNode_CopyBone",
    "AnimGraphNode_LookAt",
    "ControlRig",
    "AnimGraphNode_ControlRig",
]:
    log(name + "=" + str(hasattr(u, name)))

# Character mesh anim class
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = u.get_default_object(bp.generated_class())
try:
    mesh = cdo.get_editor_property("mesh")
    log("mesh anim=" + str(mesh.get_editor_property("anim_class") if mesh else None))
except Exception as exc:
    log("mesh fail " + repr(exc))

# Existing character components
try:
    scs = bp.simple_construction_script
    log("scs=" + str(scs))
    if scs:
        for node in scs.get_all_nodes():
            log("comp " + node.get_variable_name() + " " + str(node.component_class))
except Exception as exc:
    log("scs fail " + repr(exc))

log("done")
