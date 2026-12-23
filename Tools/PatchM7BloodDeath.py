"""Fix blood spawn source, CombatFX owner checks, and death ragdoll settle timing."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7BD " + str(msg))


def write_bp(path, dsl):
    (out / (path.split("/")[-1] + "_m7bd_src.txt")).write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_m7bd.txt")).write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log(path + " compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


fx = """(event `self.ReceiveBeginPlay`
  (`self.SetActorEnableCollision` false)
  (`self.SetActorTickInterval` 0.03)
  (set `self.LifeLeft` 0.22)
  (set `self.BloodLevel` 2)
  (bind _returnvalue (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
  (bind _returnvalue_2 (`KismetSystemLibrary.GetObjectName` _returnvalue))
  (if (`KismetStringLibrary.Contains` _returnvalue_2 "BP_CombatDirector" true)
    (set `self.BloodLevel` (`/Game/Combat/BP_CombatDirector.BloodLevel` _returnvalue)))
  (bind _returnvalue_3 (`KismetSystemLibrary.GetObjectName` (`self.GetOwner`)))
  (if (`KismetStringLibrary.Contains` _returnvalue_3 "BP_CombatShot" true)
    (set `self.FxMode` 2)
    (set `self.LifeLeft` 0.14)
    (bind _returnvalue_4 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
    (set `self.FlashMesh` _returnvalue_4)
    (`StaticMeshComponent.SetStaticMesh` _returnvalue_4 "/Engine/BasicShapes/Sphere.Sphere")
    (`SceneComponent.SetRelativeScale3D` _returnvalue_4 (0.038 0.038 0.038))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_4 "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue_4 0 "/Game/Combat/FX/M_ImpactDust.M_ImpactDust"))
  (if (and (not (`KismetStringLibrary.Contains` _returnvalue_3 "BP_CombatShot" true)) (<= (`self.BloodLevel`) 0))
    (`self.K2_DestroyActor`))
  (if (and (not (`KismetStringLibrary.Contains` _returnvalue_3 "BP_CombatShot" true)) (> (`self.BloodLevel`) 0))
    (set `self.FxMode` 3)
    (set `self.LifeLeft` 0.2)
    (if (> (`self.BloodLevel`) 2)
      (set `self.LifeLeft` 0.28))
    (bind _returnvalue_5 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
    (set `self.FlashMesh` _returnvalue_5)
    (`StaticMeshComponent.SetStaticMesh` _returnvalue_5 "/Engine/BasicShapes/Sphere.Sphere")
    (`SceneComponent.SetRelativeScale3D` _returnvalue_5 (0.034 0.02 0.02))
    (if (> (`self.BloodLevel`) 2)
      (`SceneComponent.SetRelativeScale3D` _returnvalue_5 (0.052 0.028 0.028)))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_5 "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue_5 0 "/Game/Combat/FX/M_BloodMist.M_BloodMist")
    (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (6.0 10.0 10.0) (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) 12.0)
    (if (> (`self.BloodLevel`) 1)
      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (6.0 14.0 14.0) (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) 14.0)
      (bind _returnvalue_6 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (3.2 0.0 1.0))))
      (`StaticMeshComponent.SetStaticMesh` _returnvalue_6 "/Engine/BasicShapes/Sphere.Sphere")
      (`SceneComponent.SetRelativeScale3D` _returnvalue_6 (0.016 0.016 0.016))
      (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_6 "NoCollision")
      (`PrimitiveComponent.SetMaterial` _returnvalue_6 0 "/Game/Combat/FX/M_BloodMist.M_BloodMist"))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.LifeLeft` (- (`self.LifeLeft`) DeltaSeconds))
  (if (<= (`self.LifeLeft`) 0.0)
    (`self.K2_DestroyActor`)))

(fn `UserConstructionScript`)
"""
write_bp("/Game/Combat/BP_CombatFX", fx)

for path, old, new in [
    (
        "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
        '    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`)) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        '    (if (== DamageKind 1)\n      (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (0.0 0.0 42.0)) (`self.K2_GetActorRotation`)) "AlwaysSpawn" "MultiplyWithRoot" self null))',
    ),
    (
        "/Game/Pedestrians/BP_Pedestrian",
        '    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`)) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        '    (if (== DamageKind 1)\n      (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (0.0 0.0 42.0)) (`self.K2_GetActorRotation`)) "AlwaysSpawn" "MultiplyWithRoot" self null))',
    ),
    (
        "/Game/Combat/BP_HostileNPC",
        '    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`)) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        '    (if (== DamageKind 1)\n      (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (0.0 0.0 42.0)) (`self.K2_GetActorRotation`)) "AlwaysSpawn" "MultiplyWithRoot" self null))',
    ),
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    if old not in dsl:
        if "DamageKind 1" in dsl and "CombatFX" in dsl:
            log(path + " melee blood already gated")
            continue
        raise RuntimeError("blood marker missing " + path)
    dsl = dsl.replace(old, new, 1)
    write_bp(path, dsl)

for path, old, new in [
    ("/Game/Pedestrians/BP_Pedestrian", "(set `self.RagdollAt` (+ _returnvalue 0.95))", "(set `self.RagdollAt` (+ _returnvalue 1.55))"),
    ("/Game/Combat/BP_HostileNPC", "(set `self.RagdollAt` (+ _returnvalue 0.92))", "(set `self.RagdollAt` (+ _returnvalue 1.5))"),
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    if old not in dsl:
        if new in dsl:
            log(path + " ragdoll delay already set")
            continue
        raise RuntimeError("ragdoll marker missing " + path)
    dsl = dsl.replace(old, new, 1)
    write_bp(path, dsl)

log("done")
