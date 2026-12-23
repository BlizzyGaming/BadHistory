"""Read Blueprint DSL and node schemas needed for Milestone 5 edits. Does not save."""
import unreal as u

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = []


def log(msg):
    out.append(str(msg))
    u.log("SCHEMA " + str(msg)[:500])


for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD",
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
    out.append("\n======== " + path + "\n" + dsl)

for name in [
    "NavigationSystemV1.ProjectPointToNavigation",
    "AIController.SetFocus",
    "AIController.ClearFocus",
    "AIController.MoveToLocation",
    "SkeletalMeshComponent.VisibilityBasedAnimTickOption",
    "CharacterMovementComponent.SetAvoidanceEnabled",
    "KismetMathLibrary.RandomFloatInRange",
    "Actor.K2_SetActorRotation",
]:
    try:
        schema = d.call_method("Schema", ("/Game/Pedestrians/BP_Pedestrian", name))
        out.append("\n---- " + name + "\n" + str(schema))
    except Exception as exc:
        out.append("\n---- " + name + " FAIL " + repr(exc))

report = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\ProbeNpcSchema.txt"
with open(report, "w", encoding="utf-8") as handle:
    handle.write("\n".join(out))
u.log("SCHEMA WROTE " + report)
