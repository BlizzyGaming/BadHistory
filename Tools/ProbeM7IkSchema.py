"""Probe Blueprint schemas for Control Rig lookup and variable writes."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for node in [
    "ControlRig.FindControlRigs",
    "ControlRig.SetVariableFromString",
    "ControlRig.GetVariableAsString",
    "RigHierarchy.SetGlobalTransform",
    "RigHierarchy.SetControlGlobalTransform",
    "SkeletalMeshComponent.GetAnimInstance",
    "SceneComponent.GetSocketLocation",
    "SceneComponent.GetSocketTransform",
    "KismetMathLibrary.InverseTransformLocation",
    "AnimInstance.GetOwningComponent",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7IS " + node + " " + str(schema).replace("\n", " ")[:420])
    except Exception as exc:
        u.log("M7IS fail " + node + " " + str(exc)[:180])
u.log("M7IS done")
