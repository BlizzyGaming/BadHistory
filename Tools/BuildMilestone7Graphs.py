"""Write Milestone 7 combat Blueprint graphs and defaults."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7G " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7g.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def set_defaults(path, values):
    bp = a.load_asset(path)
    cls = a.load_blueprint_class(path)
    cdo = u.get_default_object(cls)
    cdo.modify()
    for key, value in values.items():
        try:
            cdo.set_editor_property(key, value)
        except Exception as exc:
            log("default skip " + path + " " + key + " " + repr(exc))
    a.save_loaded_asset(bp, False)


write("/Game/Combat/BP_Weapon", r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickEnabled` false)
  (`self.SetActorHiddenInGame` true)
  (`self.SetActorEnableCollision` false))

(fn `UserConstructionScript`)
''')

write("/Game/Combat/BP_CombatFX", r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.05)
  (set `self.LifeLeft` 0.1)
  (bind _returnvalue (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
  (set `self.FlashMesh` _returnvalue)
  (`StaticMeshComponent.SetStaticMesh` _returnvalue "/Engine/BasicShapes/Sphere.Sphere")
  (`SceneComponent.SetRelativeScale3D` _returnvalue (0.08 0.08 0.08))
  (`PrimitiveComponent.SetCollisionEnabled` _returnvalue "NoCollision")
  (`PrimitiveComponent.SetMaterial` _returnvalue 0 "/Game/LasVegas/Materials/M_LV_Lemon.M_LV_Lemon"))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.LifeLeft` (- (`self.LifeLeft`) DeltaSeconds))
  (if (<= (`self.LifeLeft`) 0.0)
    (`self.K2_DestroyActor`)))

(fn `UserConstructionScript`)
''')

write("/Game/Combat/BP_CombatDirector", r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.35)
  (set `self.DangerUntil` 0.0)
  (set `self.DangerRadius` 2400.0)
  (if (<= (`self.VehicleDamage`) 0.0)
    (set `self.VehicleDamage` 16.0))
  (if (<= (`self.VehicleHitSpeed`) 0.0)
    (set `self.VehicleHitSpeed` 420.0))
  (if (<= (`self.CleanupRange`) 0.0)
    (set `self.CleanupRange` 4800.0)))

(event `ReportDanger`
  (params (Point :type "Vector Structure") (Kind :type Integer) (Radius :type "Float (double-precision)"))
  (set `self.DangerPoint` Point)
  (set `self.DangerKind` Kind)
  (set `self.DangerRadius` (`KismetMathLibrary.SelectFloat` Radius 2400.0 (> Radius 10.0)))
  (set `self.DangerUntil` (+ (`GameplayStatics.GetTimeSeconds`) (`KismetMathLibrary.SelectFloat` 7.5 4.5 (> Kind 1)))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (bind _player (`GameplayStatics.GetPlayerPawn` 0))
  (bind _hostiles (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
  (for _hostile _hostiles
    (bind _as_hostile (cast `/Game/Combat/BP_HostileNPC` _hostile))
    (if (and (`/Game/Combat/BP_HostileNPC.bDead` _as_hostile) (`KismetSystemLibrary.IsValid` _player) (> (`self.GetDistanceTo` _as_hostile _player) (`self.CleanupRange`)) (not (`Actor.WasRecentlyRendered` _as_hostile 1.2)))
      (`Actor.K2_DestroyActor` _as_hostile)))
  (bind _peds (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
  (for _ped _peds
    (bind _as_ped (cast `/Game/Pedestrians/BP_Pedestrian` _ped))
    (if (and (`/Game/Pedestrians/BP_Pedestrian.bDead` _as_ped) (`KismetSystemLibrary.IsValid` _player) (> (`self.GetDistanceTo` _as_ped _player) (`self.CleanupRange`)) (not (`Actor.WasRecentlyRendered` _as_ped 1.2)))
      (`Actor.K2_DestroyActor` _as_ped)))
  (if (and (> (`self.DangerUntil`) 0.0) (>= _now (`self.DangerUntil`)))
    (set `self.DangerKind` 0)))

(fn `UserConstructionScript`)
''')

write("/Game/Combat/BP_CombatTestArea", r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickEnabled` false)
  (if (<= (`self.HostileCount`) 0)
    (set `self.HostileCount` 3))
  (bind _a (`|SpawnActorFromClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C" (`KismetMathLibrary.MakeTransform` (`self.SpawnA`)) "AlwaysSpawn" "MultiplyWithRoot" self null))
  (bind _as_a (cast `/Game/Combat/BP_HostileNPC` _a))
  (set `/Game/Combat/BP_HostileNPC.WeaponSlot` _as_a 0)
  (set `/Game/Combat/BP_HostileNPC.Armed` _as_a false)
  (set `/Game/Combat/BP_HostileNPC.HomePoint` _as_a (`self.SpawnA`))
  (if (> (`self.HostileCount`) 1)
    (bind _b (`|SpawnActorFromClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C" (`KismetMathLibrary.MakeTransform` (`self.SpawnB`)) "AlwaysSpawn" "MultiplyWithRoot" self null))
    (bind _as_b (cast `/Game/Combat/BP_HostileNPC` _b))
    (set `/Game/Combat/BP_HostileNPC.WeaponSlot` _as_b 1)
    (set `/Game/Combat/BP_HostileNPC.Armed` _as_b true)
    (set `/Game/Combat/BP_HostileNPC.HomePoint` _as_b (`self.SpawnB`)))
  (if (> (`self.HostileCount`) 2)
    (bind _cc (`|SpawnActorFromClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C" (`KismetMathLibrary.MakeTransform` (`self.SpawnC`)) "AlwaysSpawn" "MultiplyWithRoot" self null))
    (bind _as_c (cast `/Game/Combat/BP_HostileNPC` _cc))
    (set `/Game/Combat/BP_HostileNPC.WeaponSlot` _as_c 1)
    (set `/Game/Combat/BP_HostileNPC.Armed` _as_c true)
    (set `/Game/Combat/BP_HostileNPC.HomePoint` _as_c (`self.SpawnC`))))

(fn `UserConstructionScript`)
''')

write("/Game/Combat/BP_HostileNPC", r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` (`KismetMathLibrary.RandomFloatInRange` 0.16 0.24))
  (`self.SpawnDefaultController`)
  (set `self.NpcRole` 2)
  (set `self.MaxHealth` 80.0)
  (set `self.Health` 80.0)
  (set `self.DetectRange` (`KismetMathLibrary.SelectFloat` 2100.0 1700.0 (> (`self.Difficulty`) 0)))
  (set `self.AttackRange` 155.0)
  (set `self.FireRange` 2200.0)
  (set `self.ReactionDelay` (`KismetMathLibrary.SelectFloat` 0.28 0.55 (> (`self.Difficulty`) 0)))
  (set `self.AttackDelay` (`KismetMathLibrary.SelectFloat` 0.85 1.25 (> (`self.Difficulty`) 0)))
  (set `self.Accuracy` (`KismetMathLibrary.SelectFloat` 0.78 0.58 (> (`self.Difficulty`) 0)))
  (set `self.DamageScale` 1.0)
  (set `self.WalkPace` 340.0)
  (set `self.HomePoint` (`self.K2_GetActorLocation`))
  (`SkeletalMeshComponent.SetSkeletalMeshAsset` (`self.Mesh`) "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")
  (`SkeletalMeshComponent.SetAnimationMode` (`self.Mesh`) "AnimationBlueprint" true)
  (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Mesh`) "/Game/Pedestrians/ABP_NPCLocomotion.ABP_NPCLocomotion_C")
  (bind _tint (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Mesh`) 0 null "None"))
  (if (`KismetSystemLibrary.IsValid` _tint)
    (`MaterialInstanceDynamic.SetVectorParameterValue` _tint "Paint Tint" (`KismetMathLibrary.MakeColor` 0.42 0.08 0.08)))
  (if (`self.Armed`)
    (set `self.MagSize` 8)
    (set `self.LoadedAmmo` 8)
    (set `self.ReserveAmmo` 24)
    (bind _gun (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
    (set `self.GunMesh` _gun)
    (`StaticMeshComponent.SetStaticMesh` _gun "/Engine/BasicShapes/Cube.Cube")
    (`SceneComponent.SetRelativeScale3D` _gun (0.18 0.04 0.08))
    (`PrimitiveComponent.SetCollisionEnabled` _gun "NoCollision")
    (`PrimitiveComponent.SetMaterial` _gun 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
    (`SceneComponent.K2_AttachToComponent` _gun (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)))

(event `ApplyCombatDamage`
  (params (Amount :type "Float (double-precision)") (DamageKind :type Integer))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (if (and (not (`self.bDead`)) (> Amount 0.0) (> (- _now (`self.LastDamageTime`)) 0.08))
    (set `self.LastDamageTime` _now)
    (set `self.Health` (`KismetMathLibrary.FMax` (- (`self.Health`) Amount) 0.0))
    (set `self.HitUntil` (+ _now 0.45))
    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Med_01.MM_HitReact_Front_Med_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (if (<= (`self.Health`) 0.0)
      (set `self.bDead` true)
      (set `self.DeadUntil` (+ _now 12.0))
      (`CharacterMovementComponent.DisableMovement` (`self.CharacterMovement`))
      (`Controller.StopMovement` (`self.GetController`))
      (`SkeletalMeshComponent.SetAnimationMode` (`self.Mesh`) "AnimationSingleNode" true)
      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision"))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (if (not (`self.bDead`))
    (bind _player (`GameplayStatics.GetPlayerCharacter` 0))
    (bind _ai (cast `AIController` (`self.GetController`)))
    (if (and (`KismetSystemLibrary.IsValid` _player) (`KismetSystemLibrary.IsValid` _ai))
      (bind _dist (`self.GetDistanceTo` _player))
      (bind _los (`Controller.LineOfSightTo` _ai _player (0.0 0.0 0.0) false))
      (bind _as_char (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` _player))
      (bind _sees (and (< _dist (`self.DetectRange`)) _los (not (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.bDead` _as_char))))
      (if _sees
        (set `self.TargetActor` _player)
        (set `self.CombatUntil` (+ _now 4.0))
        (if (< _now (`self.HitUntil`))
          (`Controller.StopMovement` _ai))
        (if (and (>= _now (`self.HitUntil`)) (`self.Reloading`) (>= _now (`self.ReloadUntil`)))
          (set `self.Reloading` false)
          (bind _need (- (`self.MagSize`) (`self.LoadedAmmo`)))
          (bind _take (`KismetMathLibrary.Min` _need (`self.ReserveAmmo`)))
          (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _take))
          (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _take)))
        (if (and (>= _now (`self.HitUntil`)) (not (`self.Reloading`)) (`self.Armed`) (<= (`self.LoadedAmmo`) 0) (> (`self.ReserveAmmo`) 0))
          (set `self.Reloading` true)
          (set `self.ReloadUntil` (+ _now 2.0))
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload.MM_Pistol_Reload" "DefaultSlot" 0.1 0.15 1.0 1 0.0 0.0))
        (if (and (>= _now (`self.HitUntil`)) (not (`self.Reloading`)) (`self.Armed`) (> (`self.LoadedAmmo`) 0) (< _dist (`self.FireRange`)) (>= _now (`self.NextAttack`)))
          (`Controller.StopMovement` _ai)
          (`self.K2_SetActorRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _player)))))
          (set `self.NextAttack` (+ _now (`self.AttackDelay`)))
          (set `self.LoadedAmmo` (- (`self.LoadedAmmo`) 1))
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Fire.MM_Pistol_Fire" "DefaultSlot" 0.05 0.1 1.0 1 0.0 0.0)
          (`GameplayStatics.PlaySound2D` "/Game/Vehicles/Audio/Skid.Skid" 0.55 1.0 0.0 null self false)
          (bind _dir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
          (if (`KismetSystemLibrary.IsValid` _dir)
            (`/Game/Combat/BP_CombatDirector.ReportDanger` _dir (`self.K2_GetActorLocation`) 2 2600.0))
          (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (+ (`self.K2_GetActorLocation`) (* (`self.GetActorForwardVector`) 70.0)) (0.0 0.0 50.0))) "AlwaysSpawn" "MultiplyWithRoot" self null)
          (if (and _los (< (`KismetMathLibrary.RandomFloat`) (`self.Accuracy`)))
            (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _as_char (* 11.0 (`self.DamageScale`)) 2)))
        (if (and (>= _now (`self.HitUntil`)) (not (`self.Armed`)) (< _dist (`self.AttackRange`)) (>= _now (`self.NextAttack`)) _los)
          (set `self.NextAttack` (+ _now (`self.AttackDelay`)))
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01.MM_Attack_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
          (`GameplayStatics.PlaySound2D` "/Engine/EngineSounds/1kSineTonePing.1kSineTonePing" 0.5 1.0 0.0 null self false)
          (bind _dir2 (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
          (if (`KismetSystemLibrary.IsValid` _dir2)
            (`/Game/Combat/BP_CombatDirector.ReportDanger` _dir2 (`self.K2_GetActorLocation`) 1 1600.0))
          (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _as_char (* 9.0 (`self.DamageScale`)) 1))
        (if (and (>= _now (`self.HitUntil`)) (not (`self.Reloading`)) (or (and (`self.Armed`) (> _dist 420.0)) (and (not (`self.Armed`)) (> _dist (`self.AttackRange`)))))
          (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`self.WalkPace`))
          (`AIController.MoveToActor` _ai _player 90.0 true true true null true)))
      (if (and (not _sees) (> _now (`self.CombatUntil`)))
        (set `self.TargetActor` null)
        (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 180.0)
        (`AIController.MoveToLocation` _ai (`self.HomePoint`) 60.0 true true true false null true)))))

(fn `UserConstructionScript`)
''')

# force rewrite hostile even if a stub event exists
log("hostile and support graphs written")
