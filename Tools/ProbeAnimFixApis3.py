"""Dump full Blueprint schemas and sports-car static mesh bounds."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\ProbeAnimFixApis3.txt")
lines = []


def log(msg):
    lines.append(str(msg))
    u.log("PROBE3 " + str(msg)[:400])


sm = a.load_asset("/Game/Vehicles/SportsCar/SM_SportsCar")
try:
    box = sm.get_bounding_box()
    log("SMBOX " + str(box))
except Exception as exc:
    log("SMBOX FAIL " + repr(exc))
try:
    log("SMBOUNDS " + str(sm.get_bounds()))
except Exception as exc:
    log("SMBOUNDS FAIL " + repr(exc))

glass = a.load_asset("/Game/Vehicles/SportsCar/SM_SportsCar_Glass")
try:
    log("GLASSBOX " + str(glass.get_bounding_box()))
except Exception as exc:
    log("GLASSBOX FAIL " + repr(exc))

pa = a.load_asset("/Game/Vehicles/SportsCar/PA_SportsCar")
log("PA " + str(pa))

for bp, names in [
    ("/Game/Pedestrians/BP_Pedestrian", [
        "SkeletalMeshComponent.SetAnimInstanceClass",
        "SkeletalMeshComponent.SetAnimationMode",
        "SceneComponent.K2_SetRelativeLocation",
        "SceneComponent.K2_SetRelativeRotation",
    ]),
    ("/Game/Traffic/BP_TrafficCar", [
        "SkeletalMeshComponent.SetAnimInstanceClass",
        "SkeletalMeshComponent.SetAnimationMode",
        "SkeletalMeshComponent.PlayAnimation",
        "SkeletalMeshComponent.OverrideAnimationData",
        "PrimitiveComponent.SetCollisionEnabled",
        "PrimitiveComponent.SetCollisionProfileName",
        "SceneComponent.K2_AttachToComponent",
        "SceneComponent.SetRelativeScale3D",
        "SceneComponent.K2_SetRelativeLocation",
        "SceneComponent.K2_SetRelativeRotation",
        "|AddComponentByClass",
        "SkeletalMeshComponent.SetSkeletalMeshAsset",
        "SceneComponent.SetWorldScale3D",
    ]),
]:
    for name in names:
        try:
            schema = d.call_method("Schema", (bp, name))
            log("SCHEMA " + name + "\n" + str(schema))
        except Exception as exc:
            log("SCHEMA " + name + " FAIL " + repr(exc))

# Confirm prototype map still has no leftover traffic car
world = u.EditorLevelLibrary.get_editor_world()
leftover = [a for a in u.EditorLevelLibrary.get_all_level_actors() if "TrafficCar" in a.get_class().get_name()]
log("LEFTOVER " + str(len(leftover)))
dirty = u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
log("DIRTYMAPS " + str(dirty))

out.write_text("\n".join(lines), encoding="utf8")
log("WROTE " + str(out))
