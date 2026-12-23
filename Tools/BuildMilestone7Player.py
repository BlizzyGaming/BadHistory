"""Write player combat, input, HUD, and CityMode wiring for Milestone 7."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7P " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7p.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


char_src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7_Character.txt").read_text(encoding="utf8")
if True:
    char_src = char_src.replace("(fn `UserConstructionScript`)", r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.0)
  (set `self.MaxHealth` 100.0)
  (set `self.Health` 100.0)
  (set `self.WeaponSlot` 0)
  (set `self.LastWeaponSlot` 1)
  (set `self.Holstered` true)
  (set `self.WeaponName` "Unarmed")
  (set `self.Loaded1` 8)
  (set `self.Reserve1` 32)
  (set `self.Loaded2` 6)
  (set `self.Reserve2` 24)
  (set `self.Loaded3` 5)
  (set `self.Reserve3` 20)
  (set `self.Loaded4` 20)
  (set `self.Reserve4` 60)
  (bind _body (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
  (set `self.GunBody` _body)
  (`StaticMeshComponent.SetStaticMesh` _body "/Engine/BasicShapes/Cube.Cube")
  (`PrimitiveComponent.SetCollisionEnabled` _body "NoCollision")
  (`PrimitiveComponent.SetMaterial` _body 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
  (`SceneComponent.SetVisibility` _body false false)
  (bind _barrel (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
  (set `self.GunBarrel` _barrel)
  (`StaticMeshComponent.SetStaticMesh` _barrel "/Engine/BasicShapes/Cylinder.Cylinder")
  (`PrimitiveComponent.SetCollisionEnabled` _barrel "NoCollision")
  (`PrimitiveComponent.SetMaterial` _barrel 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
  (`SceneComponent.SetVisibility` _barrel false false))

(event `ApplyCombatDamage`
  (params (Amount :type "Float (double-precision)") (DamageKind :type Integer))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (if (and (not (`self.bDead`)) (> Amount 0.0) (> (- _now (`self.LastDamageTime`)) 0.08))
    (bind _applied (`KismetMathLibrary.SelectFloat` (* Amount 0.3) Amount (and (`self.Blocking`) (== DamageKind 1))))
    (set `self.LastDamageTime` _now)
    (set `self.Health` (`KismetMathLibrary.FMax` (- (`self.Health`) _applied) 0.0))
    (set `self.DamageFlash` (+ _now 0.35))
    (set `self.HitUntil` (+ _now 0.4))
    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_01.MM_HitReact_Front_Lgt_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (if (<= (`self.Health`) 0.0)
      (set `self.bDead` true)
      (set `self.DeadUntil` (+ _now 2.6))
      (set `self.Aiming` false)
      (`CharacterMovementComponent.DisableMovement` (`self.CharacterMovement`))
      (`SkeletalMeshComponent.SetAnimationMode` (`self.Mesh`) "AnimationSingleNode" true)
      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false))))

(event `SelectWeapon`
  (params (Slot :type Integer))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (if (and (not (`self.bDead`)) (not (`self.Reloading`)) (not (`self.Equipping`)) (`self.IsPlayerControlled`))
    (if (== (`self.WeaponSlot`) 1)
      (set `self.Loaded1` (`self.LoadedAmmo`))
      (set `self.Reserve1` (`self.ReserveAmmo`)))
    (if (== (`self.WeaponSlot`) 2)
      (set `self.Loaded2` (`self.LoadedAmmo`))
      (set `self.Reserve2` (`self.ReserveAmmo`)))
    (if (== (`self.WeaponSlot`) 3)
      (set `self.Loaded3` (`self.LoadedAmmo`))
      (set `self.Reserve3` (`self.ReserveAmmo`)))
    (if (== (`self.WeaponSlot`) 4)
      (set `self.Loaded4` (`self.LoadedAmmo`))
      (set `self.Reserve4` (`self.ReserveAmmo`)))
    (set `self.LastWeaponSlot` (`KismetMathLibrary.SelectInt` (`self.WeaponSlot`) (`self.LastWeaponSlot`) (> (`self.WeaponSlot`) 0)))
    (set `self.WeaponSlot` Slot)
    (set `self.Holstered` (== Slot 0))
    (set `self.Aiming` false)
    (set `self.Blocking` false)
    (set `self.Equipping` (> Slot 0))
    (set `self.EquipUntil` (+ _now 0.45))
    (if (== Slot 0)
      (set `self.WeaponName` "Unarmed")
      (set `self.WeaponDamage` 12.0)
      (set `self.FireRate` 0.42)
      (set `self.MagSize` 0)
      (set `self.LoadedAmmo` 0)
      (set `self.ReserveAmmo` 0)
      (`SceneComponent.SetVisibility` (`self.GunBody`) false false)
      (`SceneComponent.SetVisibility` (`self.GunBarrel`) false false))
    (if (== Slot 1)
      (set `self.WeaponName` "M1911")
      (set `self.WeaponDamage` 18.0)
      (set `self.FireRate` 0.28)
      (set `self.ReloadTime` 1.8)
      (set `self.WeaponRange` 4500.0)
      (set `self.Accuracy` 0.92)
      (set `self.Recoil` 0.55)
      (set `self.MagSize` 8)
      (set `self.LoadedAmmo` (`self.Loaded1`))
      (set `self.ReserveAmmo` (`self.Reserve1`)))
    (if (== Slot 2)
      (set `self.WeaponName` "Revolver")
      (set `self.WeaponDamage` 28.0)
      (set `self.FireRate` 0.55)
      (set `self.ReloadTime` 2.4)
      (set `self.WeaponRange` 3800.0)
      (set `self.Accuracy` 0.88)
      (set `self.Recoil` 0.9)
      (set `self.MagSize` 6)
      (set `self.LoadedAmmo` (`self.Loaded2`))
      (set `self.ReserveAmmo` (`self.Reserve2`)))
    (if (== Slot 3)
      (set `self.WeaponName` "Shotgun")
      (set `self.WeaponDamage` 42.0)
      (set `self.FireRate` 0.9)
      (set `self.ReloadTime` 2.8)
      (set `self.WeaponRange` 1800.0)
      (set `self.Accuracy` 0.7)
      (set `self.Recoil` 1.4)
      (set `self.MagSize` 5)
      (set `self.LoadedAmmo` (`self.Loaded3`))
      (set `self.ReserveAmmo` (`self.Reserve3`)))
    (if (== Slot 4)
      (set `self.WeaponName` "Rifle")
      (set `self.WeaponDamage` 22.0)
      (set `self.FireRate` 0.14)
      (set `self.ReloadTime` 2.2)
      (set `self.WeaponRange` 7000.0)
      (set `self.Accuracy` 0.9)
      (set `self.Recoil` 0.7)
      (set `self.MagSize` 20)
      (set `self.LoadedAmmo` (`self.Loaded4`))
      (set `self.ReserveAmmo` (`self.Reserve4`)))
    (if (> Slot 0)
      (`SceneComponent.SetVisibility` (`self.GunBody`) true false)
      (`SceneComponent.SetVisibility` (`self.GunBarrel`) true false)
      (`SceneComponent.K2_AttachToComponent` (`self.GunBody`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
      (`SceneComponent.K2_AttachToComponent` (`self.GunBarrel`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
      (`SceneComponent.SetRelativeScale3D` (`self.GunBody`) (`KismetMathLibrary.SelectVector` (0.28 0.045 0.08) (`KismetMathLibrary.SelectVector` (0.34 0.05 0.09) (`KismetMathLibrary.SelectVector` (0.2 0.045 0.09) (0.16 0.04 0.08) (== Slot 2)) (== Slot 3)) (== Slot 4)))
      (`SceneComponent.SetRelativeScale3D` (`self.GunBarrel`) (`KismetMathLibrary.SelectVector` (0.035 0.035 0.42) (`KismetMathLibrary.SelectVector` (0.04 0.04 0.28) (`KismetMathLibrary.SelectVector` (0.03 0.03 0.16) (0.028 0.028 0.12) (== Slot 2)) (== Slot 3)) (== Slot 4)))
      (`SceneComponent.K2_SetRelativeLocation` (`self.GunBarrel`) (8.0 0.0 2.0) false true)
      (if (> Slot 2)
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Equip.MM_Rifle_Equip" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
        (else
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Equip.MM_Pistol_Equip" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0))))))

(event `EnhancedInput|/Game/Combat/Input/IA_Attack`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Attack.IA_Attack"))
  (:`Started`
    (bind _now (`GameplayStatics.GetTimeSeconds`))
    (if (and (`self.IsPlayerControlled`) (not (`self.bDead`)) (not (`self.Reloading`)) (not (`self.Equipping`)) (>= _now (`self.NextAttack`)))
      (if (or (== (`self.WeaponSlot`) 0) (`self.Holstered`))
        (set `self.NextAttack` (+ _now 0.42))
        (set `self.ComboIndex` (`KismetMathLibrary.SelectInt` (+ (`self.ComboIndex`) 1) 0 (< _now (`self.ComboUntil`))))
        (set `self.ComboUntil` (+ _now 0.7))
        (if (> (`self.ComboIndex`) 1)
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_03.MM_Attack_03" "DefaultSlot" 0.06 0.1 1.0 1 0.0 0.0)
          (elif (== (`self.ComboIndex`) 1)
            (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_02.MM_Attack_02" "DefaultSlot" 0.06 0.1 1.0 1 0.0 0.0)
            (else
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01.MM_Attack_01" "DefaultSlot" 0.06 0.1 1.0 1 0.0 0.0))))
        (`GameplayStatics.PlaySound2D` "/Engine/EngineSounds/1kSineTonePing.1kSineTonePing" 0.35 0.8 0.0 null self false)
        (bind _dir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
        (if (`KismetSystemLibrary.IsValid` _dir)
          (`/Game/Combat/BP_CombatDirector.ReportDanger` _dir (`self.K2_GetActorLocation`) 1 1500.0))
        (bind _start (+ (`self.K2_GetActorLocation`) (0.0 0.0 40.0)))
        (bind _end (+ _start (* (`self.GetActorForwardVector`) 145.0)))
        (bind (_hit _struck) (`KismetSystemLibrary.SphereTraceSingle` _start _end 38.0 "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
        (if _struck
          (bind _hostiles (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
          (for _hostile _hostiles
            (bind _as_hostile (cast `/Game/Combat/BP_HostileNPC` _hostile))
            (if (and (< (`self.GetDistanceTo` _as_hostile) 165.0) (> (`KismetMathLibrary.Dot_VectorVector` (`self.GetActorForwardVector`) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _as_hostile))) 0.25))
              (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _as_hostile 14.0 1)))
          (bind _peds (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
          (for _ped _peds
            (bind _as_ped (cast `/Game/Pedestrians/BP_Pedestrian` _ped))
            (if (and (< (`self.GetDistanceTo` _as_ped) 165.0) (> (`KismetMathLibrary.Dot_VectorVector` (`self.GetActorForwardVector`) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _as_ped))) 0.25))
              (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _as_ped 12.0 1))))
        (elif (<= (`self.LoadedAmmo`) 0)
          (set `self.NextAttack` (+ _now 0.35))
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_DryFire.MM_Pistol_DryFire" "DefaultSlot" 0.05 0.1 1.0 1 0.0 0.0)
          (`GameplayStatics.PlaySound2D` "/Engine/EngineSounds/1kSineTonePing.1kSineTonePing" 0.4 1.4 0.0 null self false)
          (else
            (set `self.NextAttack` (+ _now (`self.FireRate`)))
            (set `self.LoadedAmmo` (- (`self.LoadedAmmo`) 1))
            (`self.AddControllerPitchInput` (* (`self.Recoil`) -0.35))
            (if (> (`self.WeaponSlot`) 2)
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Fire.MM_Rifle_Fire" "DefaultSlot" 0.04 0.08 1.0 1 0.0 0.0)
              (else
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Fire.MM_Pistol_Fire" "DefaultSlot" 0.04 0.08 1.0 1 0.0 0.0)))
            (`GameplayStatics.PlaySound2D` "/Game/Vehicles/Audio/Skid.Skid" 0.7 1.15 0.0 null self false)
            (bind _dir2 (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
            (if (`KismetSystemLibrary.IsValid` _dir2)
              (`/Game/Combat/BP_CombatDirector.ReportDanger` _dir2 (`self.K2_GetActorLocation`) 2 2800.0))
            (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (+ (`self.K2_GetActorLocation`) (* (`self.GetActorForwardVector`) 80.0)) (0.0 0.0 55.0))) "AlwaysSpawn" "MultiplyWithRoot" self null)
            (bind _cam (`GameplayStatics.GetPlayerCameraManager` 0))
            (bind _spread (* (- 1.0 (`self.Accuracy`)) (`KismetMathLibrary.SelectFloat` 0.35 1.0 (`self.Aiming`))))
            (bind _aim (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` _cam)))
            (bind _shot (+ _aim (`KismetMathLibrary.MakeVector` (`KismetMathLibrary.RandomFloatInRange` (* _spread -1.0) _spread) (`KismetMathLibrary.RandomFloatInRange` (* _spread -1.0) _spread) (`KismetMathLibrary.RandomFloatInRange` (* _spread -0.4) (* _spread 0.4)))))
            (bind _from (`PlayerCameraManager.GetCameraLocation` _cam))
            (bind _to (+ _from (* (`KismetMathLibrary.Normal` _shot) (`self.WeaponRange`))))
            (bind (_fhit _fstruck) (`KismetSystemLibrary.LineTraceSingle` _from _to "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
            (if _fstruck
              (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` _to) "AlwaysSpawn" "MultiplyWithRoot" self null)
              (bind _hostiles2 (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
              (for _hostile2 _hostiles2
                (bind _as_hostile2 (cast `/Game/Combat/BP_HostileNPC` _hostile2))
                (if (< (`self.GetDistanceTo` _as_hostile2) (`self.WeaponRange`))
                  (bind (_hh _hs) (`KismetSystemLibrary.LineTraceSingle` _from (`self.K2_GetActorLocation` _as_hostile2) "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
                  (if (and _hs (< (`KismetMathLibrary.Vector_Distance` (`self.K2_GetActorLocation` _as_hostile2) _to) 90.0))
                    (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _as_hostile2 (`self.WeaponDamage`) 2))))
              (bind _peds2 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
              (for _ped2 _peds2
                (bind _as_ped2 (cast `/Game/Pedestrians/BP_Pedestrian` _ped2))
                (if (< (`KismetMathLibrary.Vector_Distance` (`self.K2_GetActorLocation` _as_ped2) _to) 90.0)
                  (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _as_ped2 (`self.WeaponDamage`) 2))))))))))

(event `EnhancedInput|/Game/Combat/Input/IA_Aim`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Aim.IA_Aim"))
  (:`Started`
    (if (and (`self.IsPlayerControlled`) (not (`self.bDead`)))
      (if (or (== (`self.WeaponSlot`) 0) (`self.Holstered`))
        (set `self.Blocking` true)
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatBlock.MM_CombatBlock" "DefaultSlot" 0.08 0.1 1.0 8 0.0 0.0)
        (else
          (set `self.Aiming` true)))))
  (:`Completed`
    (set `self.Blocking` false)
    (set `self.Aiming` false)))

(event `EnhancedInput|/Game/Combat/Input/IA_Reload`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Reload.IA_Reload"))
  (:`Started`
    (bind _now (`GameplayStatics.GetTimeSeconds`))
    (if (and (`self.IsPlayerControlled`) (not (`self.bDead`)) (not (`self.Holstered`)) (> (`self.WeaponSlot`) 0) (not (`self.Reloading`)) (not (`self.Equipping`)) (< (`self.LoadedAmmo`) (`self.MagSize`)) (> (`self.ReserveAmmo`) 0))
      (set `self.Reloading` true)
      (set `self.ReloadUntil` (+ _now (`self.ReloadTime`)))
      (set `self.Aiming` false)
      (if (> (`self.WeaponSlot`) 2)
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Reload.MM_Rifle_Reload" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
        (else
          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload.MM_Pistol_Reload" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)))
      (`GameplayStatics.PlaySound2D` "/Engine/VREditor/Sounds/UI/Click_on_Button.Click_on_Button" 0.45 1.0 0.0 null self false))))

(event `EnhancedInput|/Game/Combat/Input/IA_Holster`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Holster.IA_Holster"))
  (:`Started`
    (if (and (`self.IsPlayerControlled`) (not (`self.bDead`)) (not (`self.Reloading`)) (not (`self.Equipping`)))
      (if (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)))
        (set `self.Holstered` true)
        (set `self.Aiming` false)
        (`SceneComponent.K2_AttachToComponent` (`self.GunBody`) (`self.Mesh`) "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
        (`SceneComponent.K2_AttachToComponent` (`self.GunBarrel`) (`self.Mesh`) "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
        (`SceneComponent.K2_SetRelativeLocation` (`self.GunBody`) (8.0 12.0 8.0) false true)
        (`SceneComponent.K2_SetRelativeLocation` (`self.GunBarrel`) (8.0 12.0 16.0) false true)
        (elif (> (`self.LastWeaponSlot`) 0)
          (`self.SelectWeapon` (`self.LastWeaponSlot`)))))))

(event `EnhancedInput|/Game/Combat/Input/IA_Weapon1`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Weapon1.IA_Weapon1"))
  (:`Started`
    (`self.SelectWeapon` 0)))

(event `EnhancedInput|/Game/Combat/Input/IA_Weapon2`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Weapon2.IA_Weapon2"))
  (:`Started`
    (`self.SelectWeapon` 1)))

(event `EnhancedInput|/Game/Combat/Input/IA_Weapon3`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Weapon3.IA_Weapon3"))
  (:`Started`
    (`self.SelectWeapon` 2)))

(event `EnhancedInput|/Game/Combat/Input/IA_Weapon4`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Weapon4.IA_Weapon4"))
  (:`Started`
    (`self.SelectWeapon` 3)))

(event `EnhancedInput|/Game/Combat/Input/IA_Weapon5`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Combat/Input/IA_Weapon5.IA_Weapon5"))
  (:`Started`
    (`self.SelectWeapon` 4)))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (if (`self.bDead`)
    (if (>= _now (`self.DeadUntil`))
      (set `self.bDead` false)
      (set `self.Health` (`self.MaxHealth`))
      (`SkeletalMeshComponent.SetAnimationMode` (`self.Mesh`) "AnimationBlueprint" true)
      (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed_C")
      (`CharacterMovementComponent.SetMovementMode` (`self.CharacterMovement`) "MOVE_Walking" 0)
      (bind _starts (`GameplayStatics.GetAllActorsOfClass` "/Script/Engine.PlayerStart"))
      (if (> (`KismetArrayLibrary.Array_Length` _starts) 0)
        (`self.K2_TeleportTo` (`self.K2_GetActorLocation` (`KismetArrayLibrary.Array_Get` _starts 0)) (`self.K2_GetActorRotation`))))
    (elif (`self.IsPlayerControlled`)
      (if (and (`self.Reloading`) (>= _now (`self.ReloadUntil`)))
        (set `self.Reloading` false)
        (bind _need (- (`self.MagSize`) (`self.LoadedAmmo`)))
        (bind _take (`KismetMathLibrary.Min` _need (`self.ReserveAmmo`)))
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _take))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _take))
        (if (== (`self.WeaponSlot`) 1)
          (set `self.Loaded1` (`self.LoadedAmmo`))
          (set `self.Reserve1` (`self.ReserveAmmo`)))
        (if (== (`self.WeaponSlot`) 2)
          (set `self.Loaded2` (`self.LoadedAmmo`))
          (set `self.Reserve2` (`self.ReserveAmmo`)))
        (if (== (`self.WeaponSlot`) 3)
          (set `self.Loaded3` (`self.LoadedAmmo`))
          (set `self.Reserve3` (`self.ReserveAmmo`)))
        (if (== (`self.WeaponSlot`) 4)
          (set `self.Loaded4` (`self.LoadedAmmo`))
          (set `self.Reserve4` (`self.ReserveAmmo`))))
      (if (and (`self.Equipping`) (>= _now (`self.EquipUntil`)))
        (set `self.Equipping` false))
      (set `self.AimAlpha` (`KismetMathLibrary.FInterpTo` (`self.AimAlpha`) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.Aiming`)) DeltaSeconds 8.0))
      (set `SpringArmComponent.SocketOffset` (`self.CameraBoom`) (`KismetMathLibrary.MakeVector` 0.0 (* 58.0 (`self.AimAlpha`)) (* 14.0 (`self.AimAlpha`))))
      (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) (`KismetMathLibrary.Lerp` 400.0 255.0 (`self.AimAlpha`)))
      (set `CameraComponent.FieldOfView` (`self.FollowCamera`) (`KismetMathLibrary.Lerp` 90.0 72.0 (`self.AimAlpha`)))
      (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not (`self.Aiming`)))
      (set `self.bUseControllerRotationYaw` (`self.Aiming`))
      (if (and (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _now 1.4)) (not (`self.Reloading`)))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))

(fn `UserConstructionScript`)''')
    write("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", char_src)
else:
    log("character already patched")

ctrl = read("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController")
if "IMC_Combat" not in ctrl:
    ctrl = ctrl.replace(
        '(`EnhancedInputSubsystemInterface.AddMappingContext` (subsystem `EnhancedInputLocalPlayerSubsystem`) "/Game/Input/IMC_Default.IMC_Default" 0 (struct))',
        '(`EnhancedInputSubsystemInterface.AddMappingContext` (subsystem `EnhancedInputLocalPlayerSubsystem`) "/Game/Input/IMC_Default.IMC_Default" 0 (struct))\n        (`EnhancedInputSubsystemInterface.AddMappingContext` (subsystem `EnhancedInputLocalPlayerSubsystem`) "/Game/Combat/Input/IMC_Combat.IMC_Combat" 1 (struct))',
    )
    write("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController", ctrl)
else:
    log("controller already patched")

hud = read("/Game/Pedestrians/BP_StreetHUD")
if "HEALTH" not in hud:
    hud = hud.replace(
        '''(fn `UserConstructionScript`
  (`parent.UserConstructionScript`))''',
        r'''(if (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetPlayerCharacter` 0))
    (bind _as_char (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` (`GameplayStatics.GetPlayerCharacter` 0)))
    (`self.DrawRect` (struct :`R` 0.025 :`G` 0.02 :`B` 0.035 :`A` 0.72) 32.0 (- SizeY 78.0) 220.0 18.0)
    (`self.DrawRect` (struct :`R` 0.82 :`G` 0.18 :`B` 0.16 :`A` 0.95) 32.0 (- SizeY 78.0) (* 220.0 (/ (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Health` _as_char) (`KismetMathLibrary.FMax` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.MaxHealth` _as_char) 1.0))) 18.0)
    (`self.DrawText` "HEALTH" (struct :`R` 1.0 :`G` 0.9 :`B` 0.78 :`A` 1.0) 36.0 (- SizeY 104.0) null 1.05)
    (if (and (> (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _as_char) 0) (not (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Holstered` _as_char)))
      (`self.DrawText` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponName` _as_char) (struct :`R` 1.0 :`G` 0.82 :`B` 0.54 :`A` 1.0) (- SizeX 280.0) (- SizeY 108.0) null 1.2)
      (`self.DrawText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.LoadedAmmo` _as_char)) " / ") (`KismetStringLibrary.Conv_IntToString` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ReserveAmmo` _as_char))) (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0) (- SizeX 280.0) (- SizeY 78.0) null 1.45)
      (if (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Reloading` _as_char)
        (`self.DrawText` "RELOADING" (struct :`R` 1.0 :`G` 0.72 :`B` 0.32 :`A` 1.0) (- SizeX 280.0) (- SizeY 48.0) null 1.1))
      (if (<= (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.LoadedAmmo` _as_char) 0)
        (`self.DrawText` "EMPTY" (struct :`R` 1.0 :`G` 0.35 :`B` 0.28 :`A` 1.0) (- (* SizeX 0.5) 28.0) (+ (* SizeY 0.5) 28.0) null 1.15)))
    (if (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Aiming` _as_char)
      (`self.DrawRect` (struct :`R` 1.0 :`G` 0.92 :`B` 0.7 :`A` 0.9) (- (* SizeX 0.5) 2.0) (- (* SizeY 0.5) 10.0) 4.0 20.0)
      (`self.DrawRect` (struct :`R` 1.0 :`G` 0.92 :`B` 0.7 :`A` 0.9) (- (* SizeX 0.5) 10.0) (- (* SizeY 0.5) 2.0) 20.0 4.0))
    (if (> (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.DamageFlash` _as_char) (`GameplayStatics.GetTimeSeconds`))
      (`self.DrawRect` (struct :`R` 0.7 :`G` 0.05 :`B` 0.05 :`A` 0.18) 0.0 0.0 SizeX SizeY)))

(fn `UserConstructionScript`
  (`parent.UserConstructionScript`))''',
    )
    write("/Game/Pedestrians/BP_StreetHUD", hud)
else:
    log("hud already patched")

city = read("/Game/Pedestrians/BP_CityMode")
if "BP_CombatDirector" not in city:
    city = city.replace(
        '(`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficManager.BP_TrafficManager_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        '(`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficManager.BP_TrafficManager_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)\n  (`|SpawnActorFromClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)\n  (bind _area (`|SpawnActorFromClass` "/Game/Combat/BP_CombatTestArea.BP_CombatTestArea_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))\n  (bind _as_area (cast `/Game/Combat/BP_CombatTestArea` _area))\n  (set `/Game/Combat/BP_CombatTestArea.HostileCount` _as_area 3)\n  (set `/Game/Combat/BP_CombatTestArea.SpawnA` _as_area (9050.0 5450.0 111.0))\n  (set `/Game/Combat/BP_CombatTestArea.SpawnB` _as_area (9550.0 5750.0 111.0))\n  (set `/Game/Combat/BP_CombatTestArea.SpawnC` _as_area (9150.0 6050.0 111.0))',
    )
    write("/Game/Pedestrians/BP_CityMode", city)
else:
    log("city already patched")

log("player graphs done")
