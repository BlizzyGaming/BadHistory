"""Replace CombatShot BeginPlay with a minimal camera-channel hitscan for diagnosis."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary

SHOT_DSL = r'''(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.PrintString` "M7SHOTSPAWN" true true (struct))
  (`self.SetActorEnableCollision` false)
  (`self.SetActorTickInterval` 0.02)
  (set `self.LifeLeft` 2.0)
  (set `self.ShotRange` 4200.0)
  (set `self.ShotDamage` 18.0)
  (bind _owner (`self.GetOwner`))
  (bind _start (`self.K2_GetActorLocation`))
  (bind _asplayer (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` _owner))
  (if (`KismetSystemLibrary.IsValid` _asplayer)
    (set `self.ShotRange` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponRange` _asplayer))
    (set `self.ShotDamage` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponDamage` _asplayer))
    (if (== (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _asplayer) 3)
      (set `self.ShotDamage` (/ (`self.ShotDamage`) 8.0))))
  (bind _ashooter (cast `/Game/Combat/BP_HostileNPC` _owner))
  (if (`KismetSystemLibrary.IsValid` _ashooter)
    (set `self.ShotRange` (`/Game/Combat/BP_HostileNPC.FireRange` _ashooter))
    (set `self.ShotDamage` (* 11.0 (`/Game/Combat/BP_HostileNPC.DamageScale` _ashooter))))
  (set `self.TraceEnd` (+ _start (* (`self.GetActorForwardVector`) (`self.ShotRange`))))
  (`KismetSystemLibrary.PrintString` "M7SHOTEND" true true (struct))
  (bind (_outhit _struck) (`KismetSystemLibrary.LineTraceSingle` _start (`self.TraceEnd`) "TraceTypeQuery2" false (`|MakeArray` _owner) "None" true (struct) (struct) 0.0))
  (`KismetSystemLibrary.PrintString` "M7SHOTTRACE" true true (struct))
  (bind (_blocking _overlap _time _dist _loc _impact _normal _inormal _phys _hitactor) (`GameplayStatics.BreakHitResult` _outhit))
  (if _struck
    (`KismetSystemLibrary.PrintString` "M7SHOTHIT" true true (struct))
    (set `self.ImpactPoint` _impact)
    (else
      (set `self.ImpactPoint` (`self.TraceEnd`))))
  (bind _ashostile (cast `/Game/Combat/BP_HostileNPC` _hitactor))
  (bind _asped (cast `/Game/Pedestrians/BP_Pedestrian` _hitactor))
  (bind _asvictim (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` _hitactor))
  (if (and _struck (`KismetSystemLibrary.IsValid` _ashostile))
    (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _ashostile (`self.ShotDamage`) 2)
    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _inormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" _ashostile null)
    (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Flesh.SW_Impact_Flesh" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.7 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
    (elif (and _struck (`KismetSystemLibrary.IsValid` _asped))
      (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asped (`self.ShotDamage`) 2)
      (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _inormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" _asped null)
      (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Flesh.SW_Impact_Flesh" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.7 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
      (elif (and _struck (`KismetSystemLibrary.IsValid` _asvictim) (!= _asvictim _owner))
        (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _asvictim (`self.ShotDamage`) 2)
        (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _inormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" _asvictim null)
        (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Flesh.SW_Impact_Flesh" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.68 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
        (elif _struck
          (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _inormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)
          (if (> (.z _inormal) 0.65)
            (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalAsphalt.M_DecalAsphalt" (8.0 11.0 11.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _inormal) 10.0)
            (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Asphalt.SW_Impact_Asphalt" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
            (else
              (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalConcrete.M_DecalConcrete" (8.0 10.0 10.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _inormal) 10.0)
              (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Concrete.SW_Impact_Concrete" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)))))))
  (bind _flash (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
  (set `self.FlashMesh` _flash)
  (`StaticMeshComponent.SetStaticMesh` _flash "/Engine/BasicShapes/Sphere.Sphere")
  (`SceneComponent.SetRelativeScale3D` _flash (0.035 0.035 0.035))
  (`PrimitiveComponent.SetCollisionEnabled` _flash "NoCollision")
  (`PrimitiveComponent.SetMaterial` _flash 0 "/Game/Combat/FX/M_MuzzleFlash.M_MuzzleFlash")
  (bind _tracer (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
  (set `self.TracerMesh` _tracer)
  (`StaticMeshComponent.SetStaticMesh` _tracer "/Engine/BasicShapes/Cylinder.Cylinder")
  (`PrimitiveComponent.SetCollisionEnabled` _tracer "NoCollision")
  (`PrimitiveComponent.SetMaterial` _tracer 0 "/Game/Combat/FX/M_Tracer.M_Tracer")
  (bind _span (`KismetMathLibrary.FMax` (`KismetMathLibrary.Vector_Distance` _start (`self.ImpactPoint`)) 8.0))
  (`SceneComponent.K2_SetRelativeLocation` _tracer (`KismetMathLibrary.MakeVector` (* _span 0.5) 0.0 0.0) false true)
  (`SceneComponent.K2_SetRelativeRotation` _tracer (`KismetMathLibrary.MakeRotator` 0.0 90.0 0.0) false true)
  (`SceneComponent.SetRelativeScale3D` _tracer (`KismetMathLibrary.MakeVector` 0.012 0.012 (/ _span 100.0)))
  (`KismetSystemLibrary.PrintString` "M7SHOTDONE" true true (struct)))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.LifeLeft` (- (`self.LifeLeft`) DeltaSeconds))
  (if (and (`KismetSystemLibrary.IsValid` (`self.FlashMesh`)) (< (`self.LifeLeft`) 1.85))
    (`SceneComponent.SetVisibility` (`self.FlashMesh`) false false))
  (if (<= (`self.LifeLeft`) 0.0)
    (`self.K2_DestroyActor`)))

(fn `UserConstructionScript`)
'''

path = "/Game/Combat/BP_CombatShot"
(out / "BP_CombatShot_m7simple_src.txt").write_text(SHOT_DSL, encoding="utf8")
bp = a.load_asset(path)
result = d.call_method("Write", (path, SHOT_DSL, ""))
canonical = result.get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7simple.txt").write_text(canonical, encoding="utf8")
ok = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7SIM compile=" + str(ok) + " len=" + str(len(canonical)) + " query2=" + str("TraceTypeQuery2" in canonical))
