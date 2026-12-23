"""Get Blueprint schemas for FindControlRigsFromReference and RigElementKey."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for node in [
    "ControlRig.FindControlRigsFromReference",
    "ControlRig.FindControlRigs",
    "RigHierarchy.SetGlobalTransform",
    "RigVMHost.SetVariableFromString",
    "ControlRig.GetHierarchy",
    "KismetMathLibrary.MakeTransform",
    "Utilities|Struct|Make RigElementKey",
    "RigElementKey",
    "|MakeRigElementKey",
    "KismetMathLibrary.Conv_VectorToTransform",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7FR " + node + " " + str(schema).replace("\n", " ")[:500])
    except Exception as exc:
        u.log("M7FR fail " + node + " " + str(exc)[:160])

bel = u.BlueprintEditorLibrary
graph = bel.find_event_graph(u.load_asset(bp) or u.EditorAssetLibrary.load_asset(bp))
for query in ["Make RigElementKey", "RigElementKey", "FindControlRigsFromReference"]:
    try:
        refs = bel.find_node_references(graph, query)
        u.log("M7FR refs " + query + "=" + str(refs)[:500])
    except Exception as exc:
        u.log("M7FR refs fail " + query + " " + repr(exc)[:120])
u.log("M7FR done")
