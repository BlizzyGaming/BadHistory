import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
lines = []

def log(msg):
    lines.append(str(msg))
    u.log("M7F " + str(msg)[:500])

for node in [
    "KismetSystemLibrary.LineTraceSingle",
    "GameplayStatics.BreakHitResult",
    "KismetMathLibrary.MakeRotFromX",
    "KismetMathLibrary.MakeRotFromZ",
    "KismetMathLibrary.FindLookAtRotation",
    "KismetMathLibrary.RandomUnitVector",
    "KismetMathLibrary.RandomFloatInRange",
    "KismetMathLibrary.GetForwardVector",
    "KismetMathLibrary.Add_VectorVector",
    "KismetMathLibrary.Multiply_VectorFloat",
    "KismetMathLibrary.Vector_Distance",
    "KismetMathLibrary.Normal",
    "Actor.GetActorForwardVector",
    "GameplayStatics.SpawnDecalAtLocation",
    "GameplayStatics.SpawnDecalAttached",
    "AnimInstance.PlaySlotAnimationAsDynamicMontage",
    "PrimitiveComponent.SetScalarParameterValueOnMaterials",
    "MaterialInstanceDynamic.SetVectorParameterValue",
    "KismetArrayLibrary.MakeArray",
    "GameplayStatics.GetSurfaceType",
    "PhysicalMaterial.SurfaceType",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        log("SCHEMA " + node)
        log(str(schema))
    except Exception as exc:
        log("SCHEMA fail " + node + " " + str(exc)[:240])

# class defaults node names
for node in [
    "GameplayStatics.GetGameInstance",
    "KismetSystemLibrary.GetClassDisplayName",
    "Class.GetDefaultObject",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        log("SCHEMA " + node + " " + str(schema).replace("\n", " ")[:300])
    except Exception as exc:
        log("SCHEMA fail " + node + " " + str(exc)[:200])

# materials
for path in [
    "/Game/LasVegas/Materials/M_LV_Road",
    "/Game/LasVegas/Materials/M_LV_Walk",
    "/Game/LasVegas/Materials/M_LV_Metal",
    "/Game/LasVegas/Materials/M_LV_Glass",
    "/Game/LasVegas/Materials/M_LV_Sand",
    "/Game/LasVegas/Materials/M_LV_Clay",
    "/Game/LasVegas/Materials/M_LV_Lemon",
]:
    mat = a.load_asset(path)
    phys = None
    try:
        phys = mat.get_editor_property("phys_material")
    except Exception as exc:
        phys = "err " + str(exc)
    u.log("M7F mat " + path + " phys=" + str(phys))

# engine particles
for path in [
    "/Engine/EditorMaterials/Cascade/CASC_Cross",
    "/Engine/EngineMaterials/DefaultParticle",
    "/Engine/EngineDebugMaterials/M_SimpleUnlitTranslucent",
    "/Engine/BasicShapes/Cylinder",
    "/Engine/BasicShapes/Sphere",
    "/Engine/EngineMaterials/DefaultDeferredDecalMaterial",
    "/Engine/EngineMaterials/DefaultDecalMaterial",
]:
    u.log("M7F asset " + path + " " + str(a.does_asset_exist(path)))

# ABP parent / graphs
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
u.log("M7F abp=" + str(abp.get_class().get_name() if abp else None))
try:
    dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "", False)).get_editor_property("dsl") or ""
    (out / "ABP_Unarmed_m7c.txt").write_text(dsl, encoding="utf8")
    u.log("M7F abp dsl len=" + str(len(dsl)))
except Exception as exc:
    u.log("M7F abp read fail " + repr(exc))

(out / "M7CombatFixProbe.txt").write_text("\n".join(lines), encoding="utf8")
u.log("M7F done")
