"""Probe navigation projection node schema. Does not save."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = []
for name in [
    "NavigationSystemV1.K2_ProjectPointToNavigation",
    "AIController.K2_SetFocus",
    "AIController.K2_ClearFocus",
    "KismetMathLibrary.RandomFloat",
    "KismetMathLibrary.Vector_Distance",
    "SkinnedMeshComponent.SetVisibilityBasedAnimTickOption",
]:
    try:
        schema = d.call_method("Schema", ("/Game/Pedestrians/BP_WalkRoute", name))
        out.append("---- " + name + "\n" + str(schema))
    except Exception as exc:
        out.append("---- " + name + " FAIL " + repr(exc))
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\ProbeNavSchema.txt"
open(path, "w", encoding="utf-8").write("\n\n".join(out))
u.log("NAV SCHEMA WROTE " + path)
