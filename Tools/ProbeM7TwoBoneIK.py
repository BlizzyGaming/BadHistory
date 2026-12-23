"""Inspect AnimGraph nodes and TwoBoneIK library signature."""
import unreal as u

def log(msg):
    u.log("M7IK " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = None
for g in abp.get_animation_graphs():
    if g.get_name() == "AnimGraph":
        anim = g
        break

classes = [
    "AnimGraphNode_Root",
    "AnimGraphNode_StateMachine",
    "AnimGraphNode_Slot",
    "AnimGraphNode_LocalToComponentSpace",
    "AnimGraphNode_ComponentToLocalSpace",
    "AnimGraphNode_TwoBoneIK",
    "AnimGraphNode_Fabrik",
    "AnimGraphNode_ModifyBone",
    "AnimGraphNode_SaveCachedPose",
    "AnimGraphNode_UseCachedPose",
    "AnimGraphNode_LayeredBoneBlend",
    "AnimGraphNode_BlendListByBool",
    "EdGraphNode",
]
for name in classes:
    cls = getattr(u, name, None)
    if not cls:
        log("missing class " + name)
        continue
    try:
        nodes = anim.get_graph_nodes_of_class(cls.static_class() if hasattr(cls, "static_class") else cls)
        log(name + " count=" + str(len(nodes)))
        for n in nodes:
            log("  " + n.get_name() + " title=" + str(u.BlueprintEditorLibrary.get_node_title(n) if hasattr(u.BlueprintEditorLibrary, "get_node_title") else ""))
            try:
                pins = n.get_editor_property("pins")
            except Exception:
                pins = []
            try:
                log("   pins attr=" + ",".join([p.get_name() for p in n.pins]) if hasattr(n, "pins") else "no pins attr")
            except Exception as exc:
                log("   pins fail " + repr(exc))
    except Exception as exc:
        log(name + " fail " + repr(exc))

lib = u.AnimGraphLibrary
log("two_bone_ik doc=" + str(lib.two_bone_ik.__doc__))
log("lib dir=" + ",".join([n for n in dir(lib) if not n.startswith("_")]))

# Try listing graphs
try:
    names = u.BlueprintEditorLibrary.list_graph_names(abp)
    log("graph names=" + ",".join([str(n) for n in names]))
except Exception as exc:
    log("list graphs fail " + repr(exc))

# Character ABP variables via generated class
try:
    gen = abp.generated_class()
    cdo = u.get_default_object(gen)
    log("abp cdo=" + str(cdo))
    for prop in ["left_hand_ik", "LeftHandIK", "ik_alpha"]:
        try:
            log("abp prop " + prop + "=" + str(cdo.get_editor_property(prop)))
        except Exception as exc:
            log("abp prop " + prop + " fail")
except Exception as exc:
    log("abp cdo fail " + repr(exc))

log("done")
