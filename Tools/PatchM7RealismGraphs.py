"""Replace cone gun damage and lemon FX with hitscan shots, blood, and weapon handling."""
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
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    (out / (path.split("/")[-1] + "_m7g_src.txt")).write_text(source or "", encoding="utf8")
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


SHOT_DSL = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorEnableCollision` false)
  (`self.SetActorTickInterval` 0.02)
  (set `self.LifeLeft` 0.09)
  (set `self.bResolved` false)
  (bind _shooter (`self.GetOwner`))
  (bind _start (`self.K2_GetActorLocation`))
  (bind _fwd (`self.GetActorForwardVector`))
  (set `self.ShotRange` 4200.0)
  (set `self.ShotDamage` 18.0)
  (bind _asplayer (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` _shooter))
  (if (`KismetSystemLibrary.IsValid` _asplayer)
    (set `self.ShotRange` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponRange` _asplayer))
    (set `self.ShotDamage` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponDamage` _asplayer))
    (if (== (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _asplayer) 3)
      (set `self.ShotDamage` (/ (`self.ShotDamage`) 8.0))))
  (bind _ashooterhostile (cast `/Game/Combat/BP_HostileNPC` _shooter))
  (if (`KismetSystemLibrary.IsValid` _ashooterhostile)
    (set `self.ShotRange` (`/Game/Combat/BP_HostileNPC.FireRange` _ashooterhostile))
    (set `self.ShotDamage` (* 11.0 (`/Game/Combat/BP_HostileNPC.DamageScale` _ashooterhostile))))
  (set `self.TraceEnd` (+ _start (* _fwd (`self.ShotRange`))))
  (bind (_outhit _struck) (`KismetSystemLibrary.LineTraceSingle` _start (`self.TraceEnd`) "TraceTypeQuery1" false (`|MakeArray` _shooter :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
  (bind (_blocking _overlap _time _dist _loc _impact _normal _inormal _phys _hitactor _hitcomp _hitbone _bone _item _elem _face _tstart _tend) (`GameplayStatics.BreakHitResult` _outhit))
  (if _struck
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
      (elif (and _struck (`KismetSystemLibrary.IsValid` _asvictim) (!= _asvictim _shooter))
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
  (set `self.bResolved` true))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.LifeLeft` (- (`self.LifeLeft`) DeltaSeconds))
  (if (and (`KismetSystemLibrary.IsValid` (`self.FlashMesh`)) (< (`self.LifeLeft`) 0.045))
    (`SceneComponent.SetVisibility` (`self.FlashMesh`) false false))
  (if (<= (`self.LifeLeft`) 0.0)
    (`self.K2_DestroyActor`)))

(fn `UserConstructionScript`)
'''

FX_DSL = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorEnableCollision` false)
  (`self.SetActorTickInterval` 0.03)
  (set `self.LifeLeft` 0.22)
  (set `self.BloodLevel` 2)
  (bind _dir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
  (if (`KismetSystemLibrary.IsValid` _dir)
    (set `self.BloodLevel` (`/Game/Combat/BP_CombatDirector.BloodLevel` _dir)))
  (bind _owner (`self.GetOwner`))
  (bind _shot (cast `/Game/Combat/BP_CombatShot` _owner))
  (if (`KismetSystemLibrary.IsValid` _shot)
    (set `self.FxMode` 2)
    (set `self.LifeLeft` 0.16)
    (bind _dust (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
    (set `self.FlashMesh` _dust)
    (`StaticMeshComponent.SetStaticMesh` _dust "/Engine/BasicShapes/Sphere.Sphere")
    (`SceneComponent.SetRelativeScale3D` _dust (0.045 0.045 0.045))
    (`PrimitiveComponent.SetCollisionEnabled` _dust "NoCollision")
    (`PrimitiveComponent.SetMaterial` _dust 0 "/Game/Combat/FX/M_ImpactDust.M_ImpactDust")
    (elif (<= (`self.BloodLevel`) 0)
      (`self.K2_DestroyActor`)
      (else
        (set `self.FxMode` 3)
        (set `self.LifeLeft` (+ 0.16 (* 0.05 (`self.BloodLevel`))))
        (bind _mist (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
        (set `self.FlashMesh` _mist)
        (`StaticMeshComponent.SetStaticMesh` _mist "/Engine/BasicShapes/Sphere.Sphere")
        (`SceneComponent.SetRelativeScale3D` _mist (`KismetMathLibrary.MakeVector` (+ 0.028 (* 0.01 (`self.BloodLevel`))) (+ 0.028 (* 0.01 (`self.BloodLevel`))) (+ 0.028 (* 0.01 (`self.BloodLevel`)))))
        (`PrimitiveComponent.SetCollisionEnabled` _mist "NoCollision")
        (`PrimitiveComponent.SetMaterial` _mist 0 "/Game/Combat/FX/M_BloodMist.M_BloodMist")
        (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (`KismetMathLibrary.MakeVector` 8.0 (+ 7.0 (* 2.0 (`self.BloodLevel`))) (+ 7.0 (* 2.0 (`self.BloodLevel`)))) (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) (+ 8.0 (* 3.0 (`self.BloodLevel`)))))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.LifeLeft` (- (`self.LifeLeft`) DeltaSeconds))
  (if (<= (`self.LifeLeft`) 0.0)
    (`self.K2_DestroyActor`)))

(fn `UserConstructionScript`)
'''

write("/Game/Combat/BP_CombatShot", SHOT_DSL)
write("/Game/Combat/BP_CombatFX", FX_DSL)

# Character
char_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = read(char_path)
(out / "BP_ThirdPersonCharacter_m7g_before.txt").write_text(dsl, encoding="utf8")

old_fire = '''            (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle")) "AlwaysSpawn" "MultiplyWithRoot" self null)
            (bind _outactors_3 (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
            (for _array_element_3 _outactors_3
              (bind _asbp_hostile_npc_2 (cast `/Game/Combat/BP_HostileNPC` _array_element_3))
              (if (and (< (`self.GetDistanceTo` _asbp_hostile_npc_2) (`self.WeaponRange`)) (> (`KismetMathLibrary.Dot_VectorVector` _returnvalue_6 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` _asbp_hostile_npc_2))) _returnvalue_7) (`Controller.LineOfSightTo` _returnvalue_5 _asbp_hostile_npc_2 (0.0 0.0 0.0) false))
                (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc_2 (`self.WeaponDamage`) 2)
                (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation` _asbp_hostile_npc_2)) "AlwaysSpawn" "MultiplyWithRoot" self null)))
            (bind _outactors_4 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
            (for _array_element_4 _outactors_4
              (bind _asbp_pedestrian_2 (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_4))
              (if (and (< (`self.GetDistanceTo` _asbp_pedestrian_2) (`self.WeaponRange`)) (> (`KismetMathLibrary.Dot_VectorVector` _returnvalue_6 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` _asbp_pedestrian_2))) _returnvalue_7) (`Controller.LineOfSightTo` _returnvalue_5 _asbp_pedestrian_2 (0.0 0.0 0.0) false))
                (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian_2 (`self.WeaponDamage`) 2)
                (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation` _asbp_pedestrian_2)) "AlwaysSpawn" "MultiplyWithRoot" self null)))'''

def pellet(spread):
    return (
        "            (bind _shotrot (`KismetMathLibrary.MakeRotator` (.roll (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)) "
        "(+ (.pitch (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)) (`KismetMathLibrary.RandomFloatInRange` "
        + str(-spread) + " " + str(spread) + ")) (+ (.yaw (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)) (`KismetMathLibrary.RandomFloatInRange` "
        + str(-spread) + " " + str(spread) + "))))\n"
        "            (`|SpawnActorFromClass` \"/Game/Combat/BP_CombatShot.BP_CombatShot_C\" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) \"Muzzle\") _shotrot (1.0 1.0 1.0)) \"AlwaysSpawn\" \"MultiplyWithRoot\" self null)"
    )

shotgun_lines = "\n".join(pellet(2.4) for _ in range(8))
new_fire = (
    "            (if (== (`self.WeaponSlot`) 3)\n"
    + shotgun_lines + "\n"
    "              (elif (== (`self.WeaponSlot`) 2)\n"
    + pellet(0.55) + "\n"
    "                (elif (== (`self.WeaponSlot`) 4)\n"
    + pellet(0.38) + "\n"
    "                  (else\n"
    + pellet(0.32) + "))))"
)

if old_fire not in dsl:
    raise RuntimeError("character fire marker missing")
dsl = dsl.replace(old_fire, new_fire, 1)

old_attach = '''      (`SceneComponent.K2_AttachToComponent` (`self.GunMesh`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
      (`SceneComponent.SetRelativeScale3D` (`self.GunMesh`) (1.0 1.0 1.0))
      (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (`KismetMathLibrary.SelectVector` (4.0 2.0 -1.0) (`KismetMathLibrary.SelectVector` (-10.0 2.0 -1.0) (`KismetMathLibrary.SelectVector` (1.0 2.0 -1.0) (2.0 2.0 -1.0) (== Slot 2)) (== Slot 3)) (== Slot 4)) false true)
      (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` 0.0) false true)'''

new_attach = '''      (`SceneComponent.K2_AttachToComponent` (`self.GunMesh`) (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
      (`SceneComponent.SetRelativeScale3D` (`self.GunMesh`) (1.0 1.0 1.0))
      (if (== Slot 1)
        (set `self.GripX` 1.4)
        (set `self.GripY` 1.1)
        (set `self.GripZ` -0.6)
        (set `self.GripPitch` 0.0)
        (set `self.GripYaw` 0.0)
        (set `self.GripRoll` 0.0)
        (set `self.LeftGripX` 1.5)
        (set `self.LeftGripY` 0.0)
        (set `self.LeftGripZ` 4.2)
        (set `self.HandlingProfile` 1)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 0.35))
      (if (== Slot 2)
        (set `self.GripX` 0.6)
        (set `self.GripY` 1.0)
        (set `self.GripZ` -0.4)
        (set `self.GripPitch` 0.0)
        (set `self.GripYaw` 0.0)
        (set `self.GripRoll` 0.0)
        (set `self.LeftGripX` 3.2)
        (set `self.LeftGripY` 0.0)
        (set `self.LeftGripZ` 5.0)
        (set `self.HandlingProfile` 2)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 0.35))
      (if (== Slot 3)
        (set `self.GripX` 16.0)
        (set `self.GripY` 1.6)
        (set `self.GripZ` -1.8)
        (set `self.GripPitch` 0.0)
        (set `self.GripYaw` 0.0)
        (set `self.GripRoll` 0.0)
        (set `self.LeftGripX` 24.0)
        (set `self.LeftGripY` 0.0)
        (set `self.LeftGripZ` 1.6)
        (set `self.HandlingProfile` 3)
        (set `self.PelletCount` 8)
        (set `self.LeftHandIK` 1.0))
      (if (== Slot 4)
        (set `self.GripX` 8.0)
        (set `self.GripY` 1.4)
        (set `self.GripZ` -1.4)
        (set `self.GripPitch` 0.0)
        (set `self.GripYaw` 0.0)
        (set `self.GripRoll` 0.0)
        (set `self.LeftGripX` 20.0)
        (set `self.LeftGripY` 0.0)
        (set `self.LeftGripZ` 1.2)
        (set `self.HandlingProfile` 3)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 1.0))
      (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (`KismetMathLibrary.MakeVector` (`self.GripX`) (`self.GripY`) (`self.GripZ`)) false true)
      (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` (`self.GripRoll`) (`self.GripPitch`) (`self.GripYaw`)) false true)'''

if old_attach not in dsl:
    raise RuntimeError("character attach marker missing")
dsl = dsl.replace(old_attach, new_attach, 1)

old_idle = '''      (if (and (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _returnvalue 1.4)) (not (`self.Reloading`)) (>= _returnvalue (`self.CombatIdleUntil`)))
        (set `self.CombatIdleUntil` (+ _returnvalue 1.15))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))'''

new_idle = '''      (if (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)) (not (`self.Reloading`)) (not (`self.Equipping`)) (>= _returnvalue (`self.CombatHoldUntil`)))
        (set `self.CombatHoldUntil` (+ _returnvalue 0.82))
        (if (> (`self.WeaponSlot`) 2)
          (if (`self.Aiming`)
            (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
            (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 350.0)
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/Jog/MF_Rifle_Jog_Fwd.MF_Rifle_Jog_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
              (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 20.0)
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/Walk/MF_Rifle_Walk_Fwd.MF_Rifle_Walk_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
                (else
                  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)))))
          (else
            (if (`self.Aiming`)
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
              (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 350.0)
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/Jog/MF_Pistol_Jog_Fwd.MF_Pistol_Jog_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
                (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 20.0)
                  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/Walk/MF_Pistol_Walk_Fwd.MF_Pistol_Walk_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
                  (else
                    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)))))))
      (if (and (or (== (`self.WeaponSlot`) 0) (`self.Holstered`)) (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _returnvalue 1.4)) (not (`self.Reloading`)) (>= _returnvalue (`self.CombatIdleUntil`)))
        (set `self.CombatIdleUntil` (+ _returnvalue 1.15))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))'''

if old_idle not in dsl:
    raise RuntimeError("character idle marker missing")
dsl = dsl.replace(old_idle, new_idle, 1)

old_dmg = '''    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_01.MM_HitReact_Front_Lgt_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (if (<= (`self.Health`) 0.0)'''
new_dmg = '''    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_01.MM_HitReact_Front_Lgt_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`)) "AlwaysSpawn" "MultiplyWithRoot" self null)
    (if (<= (`self.Health`) 0.0)'''
if old_dmg not in dsl:
    raise RuntimeError("character damage marker missing")
dsl = dsl.replace(old_dmg, new_dmg, 1)

old_death = '''      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false))))'''
new_death = '''      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 34.0 34.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 16.0))))'''
if old_death not in dsl:
    raise RuntimeError("character death marker missing")
dsl = dsl.replace(old_death, new_death, 1)

write(char_path, dsl)

# Hostile
hostile_path = "/Game/Combat/BP_HostileNPC"
hdsl = read(hostile_path)
old_hfire = '''          (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle")) "AlwaysSpawn" "MultiplyWithRoot" self null)
          (if (and _returnvalue_5 (< (`KismetMathLibrary.RandomFloat`) (`self.Accuracy`)))
            (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _asbp_third_person_character (* 11.0 (`self.DamageScale`)) 2)))'''
new_hfire = '''          (bind _hrot (`KismetMathLibrary.FindLookAtRotation` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle") (`self.K2_GetActorLocation` _returnvalue_2)))
          (bind _hspread (`KismetMathLibrary.SelectFloat` 0.4 2.4 (< (`KismetMathLibrary.RandomFloat`) (`self.Accuracy`))))
          (`|SpawnActorFromClass` "/Game/Combat/BP_CombatShot.BP_CombatShot_C" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle") (`KismetMathLibrary.MakeRotator` (.roll _hrot) (+ (.pitch _hrot) (`KismetMathLibrary.RandomFloatInRange` (* _hspread -1.0) _hspread)) (+ (.yaw _hrot) (`KismetMathLibrary.RandomFloatInRange` (* _hspread -1.0) _hspread))) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))'''
if old_hfire not in hdsl:
    raise RuntimeError("hostile fire marker missing")
hdsl = hdsl.replace(old_hfire, new_hfire, 1)

old_hdmg = '''    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Med_01.MM_HitReact_Front_Med_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (if (<= (`self.Health`) 0.0)'''
new_hdmg = '''    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Med_01.MM_HitReact_Front_Med_01" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`)) "AlwaysSpawn" "MultiplyWithRoot" self null)
    (if (<= (`self.Health`) 0.0)'''
if old_hdmg not in hdsl:
    raise RuntimeError("hostile damage marker missing")
hdsl = hdsl.replace(old_hdmg, new_hdmg, 1)

old_hdeath = '''      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")'''
new_hdeath = '''      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 36.0 36.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 18.0)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")'''
if old_hdeath not in hdsl:
    raise RuntimeError("hostile death marker missing")
hdsl = hdsl.replace(old_hdeath, new_hdeath, 1)

old_hgrip = '''    (`SceneComponent.K2_SetRelativeLocation` _returnvalue (2.0 2.0 -1.0) false true)))'''
new_hgrip = '''    (`SceneComponent.K2_SetRelativeLocation` _returnvalue (1.4 1.1 -0.6) false true)
    (`SceneComponent.K2_SetRelativeRotation` _returnvalue (`KismetMathLibrary.MakeRotator` 0.0) false true)
    (set `self.HandlingProfile` 1)))'''
if old_hgrip not in hdsl:
    raise RuntimeError("hostile grip marker missing")
hdsl = hdsl.replace(old_hgrip, new_hgrip, 1)
write(hostile_path, hdsl)

# Pedestrian
ped_path = "/Game/Pedestrians/BP_Pedestrian"
pdsl = read(ped_path)
old_pdmg = '''    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_02.MM_HitReact_Front_Lgt_02" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (if (<= (`self.Health`) 0.0)'''
new_pdmg = '''    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_02.MM_HitReact_Front_Lgt_02" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (set `self.WoundCount` (+ (`self.WoundCount`) 1))
    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`)) "AlwaysSpawn" "MultiplyWithRoot" self null)
    (if (<= (`self.Health`) 0.0)'''
if old_pdmg not in pdsl:
    raise RuntimeError("ped damage marker missing")
pdsl = pdsl.replace(old_pdmg, new_pdmg, 1)
old_pdeath = '''      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")'''
new_pdeath = '''      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 32.0 32.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 18.0)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")'''
if old_pdeath not in pdsl:
    raise RuntimeError("ped death marker missing")
pdsl = pdsl.replace(old_pdeath, new_pdeath, 1)
write(ped_path, pdsl)

# Director blood default
dir_path = "/Game/Combat/BP_CombatDirector"
ddsl = read(dir_path)
old_dbegin = '''  (if (<= (`self.MinBodyRange`) 0.0)
    (set `self.MinBodyRange` 1600.0)))'''
new_dbegin = '''  (if (<= (`self.MinBodyRange`) 0.0)
    (set `self.MinBodyRange` 1600.0))
  (if (< (`self.BloodLevel`) 0)
    (set `self.BloodLevel` 2)))'''
if old_dbegin not in ddsl:
    raise RuntimeError("director marker missing")
ddsl = ddsl.replace(old_dbegin, new_dbegin, 1)
write(dir_path, ddsl)

log("graphs done")
