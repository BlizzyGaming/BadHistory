"""Inspect AnimGraph pins and try to create an IK Rig node from the palette."""
import unreal as u

def log(msg):
    u.log("M7AP " + str(msg))

bel = u.BlueprintEditorLibrary
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = bel.find_graph(abp, "AnimGraph")
log("anim=" + str(anim))

for cls_name in ["AnimGraphNode_Slot", "AnimGraphNode_ControlRig", "AnimGraphNode_Root"]:
    nodes = anim.get_graph_nodes_of_class(getattr(u, cls_name))
    for n in nodes:
        log(cls_name + " " + n.get_name() + " title=" + str(bel.get_node_title(n)))
        try:
            pins = bel.list_all_pins(n)
            log(" pins=" + str(len(pins)))
            for p in pins:
                log("  pin=" + str(p) + " dir=" + ",".join([x for x in dir(p) if not x.startswith("_")][:30]))
                try:
                    log("   dict=" + str(p.to_dict()) if hasattr(p, "to_dict") else str(p))
                except Exception:
                    pass
                for attr in ["pin_name", "name", "direction", "linked_to"]:
                    try:
                        log("   " + attr + "=" + str(p.get_editor_property(attr)))
                    except Exception:
                        pass
        except Exception as exc:
            log(" pins fail " + repr(exc))

# Palette search
for query in ["IKRig", "IK Rig", "AnimGraphNode_IKRig", "TwoBoneIK", "Two Bone IK"]:
    try:
        refs = bel.find_node_references(anim, query)
        log("refs " + query + "=" + str(refs))
    except Exception as exc:
        log("refs " + query + " fail " + repr(exc)[:160])
    try:
        pals = bel.get_palette_entries_for_reference(anim, query) if hasattr(bel, "get_palette_entries_for_reference") else None
        log("palette " + query + "=" + str(pals)[:300])
    except Exception as exc:
        log("palette " + query + " fail " + repr(exc)[:160])

# Try create from common references
for ref in [
    "AnimGraphNode_IKRig",
    "/Script/IKRigDeveloper.AnimGraphNode_IKRig",
    "IKRig",
]:
    try:
        node = bel.create_node_from_reference(anim, ref, u.IntPoint(400, 200))
        log("create " + ref + "=" + str(node))
    except Exception as exc:
        log("create " + ref + " fail " + repr(exc)[:180])

log("ikrig count=" + str(len(anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig))))
log("done")
