"""Find the Blueprint node name for ControlRig.FindControlRigs."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for node in [
    "ControlRig.FindControlRigs",
    "ControlRigBlueprintLibrary.FindControlRigs",
    "ControlRigBlueprintLibrary.FindControlRigsFromReference",
    "RigVMHost.FindControlRigs",
    "|FindControlRigs",
    "FindControlRigs",
    "ControlRig.GetHierarchy",
    "RigHierarchy.MakeControlElementKey",
    "KismetMathLibrary.MakeTransform",
    "KismetMathLibrary.InverseTransformLocation",
    "SceneComponent.K2_GetComponentToWorld",
    "SceneComponent.GetSocketLocation",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7FN " + node + " " + str(schema).replace("\n", " ")[:420])
    except Exception as exc:
        u.log("M7FN fail " + node + " " + str(exc)[:160])
u.log("M7FN done")
