"""Probe Make RigElementKey and string conversion schemas."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for node in [
    "make RigElementKey",
    "make ControlRigAssetStrongReference",
    "KismetStringLibrary.Conv_DoubleToString",
    "KismetStringLibrary.Conv_FloatToString",
    "KismetStringLibrary.BuildString_Double",
    "KismetArrayLibrary.Array_Length",
    "KismetArrayLibrary.Array_Get",
    "KismetMathLibrary.MakeTransform",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7MK " + node + " " + str(schema).replace("\n", " ")[:500])
    except Exception as exc:
        u.log("M7MK fail " + node + " " + str(exc)[:160])
u.log("M7MK done")
