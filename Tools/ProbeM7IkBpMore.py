"""Search Blueprint palette and ControlRigComponent APIs for gameplay IK driving."""
import unreal as u

def log(msg):
    u.log("M7BM " + str(msg))

bel = u.BlueprintEditorLibrary
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
if not bp:
    bp = u.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
log("bp=" + str(bp))
graph = None
try:
    graph = bel.find_event_graph(bp)
except Exception as exc:
    log("event graph fail " + repr(exc)[:80])
log("graph=" + str(graph))
if graph:
    for query in ["FindControlRigs", "Find Control Rigs", "Control Rig", "GetHierarchy", "SetGlobalTransform", "Set Variable From String"]:
        try:
            refs = bel.find_node_references(graph, query)
            log("refs " + query + "=" + str(refs)[:400])
        except Exception as exc:
            log("refs " + query + " fail " + repr(exc)[:120])

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for node in [
    "ControlRigComponent.SetControlRigAssetReference",
    "ControlRigComponent.AddMappedCompleteSkeletalMesh",
    "ControlRigComponent.SetBoneInitialTransformsFromSkeletalMesh",
    "ControlRigComponent.Update",
    "ControlRigComponent.SetControlTransform",
    "ControlRigComponent.GetControlRig",
    "Actor.AddComponentByClass",
    "|AddComponentByClass",
    "RigHierarchy.MakeElementKey",
    "ControlRigBlueprintLibrary.FindControlRigs",
]:
    try:
        schema = d.call_method("Schema", ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", node))
        log("schema " + node + " " + str(schema).replace("\n", " ")[:360])
    except Exception as exc:
        log("schema fail " + node + " " + str(exc)[:140])

log("comp methods=" + ",".join([n for n in dir(u.ControlRigComponent) if "control" in n.lower() or "rig" in n.lower() or "mapped" in n.lower()][:40]))
log("done")
