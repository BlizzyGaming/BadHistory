"""Apply corrected character, hostile, pedestrian, director, and tracer graph patches."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7G3 " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    (out / (path.split("/")[-1] + "_m7g3_src.txt")).write_text(source or "", encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7g3.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def pellet(name, spread):
    return (
        "            (bind _"
        + name
        + " (`KismetMathLibrary.MakeRotator` (.roll (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)) "
        "(+ (.pitch (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)) (`KismetMathLibrary.RandomFloatInRange` "
        + str(-spread) + " " + str(spread) + ")) (+ (.yaw (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)) (`KismetMathLibrary.RandomFloatInRange` "
        + str(-spread) + " " + str(spread) + "))))\n"
        "            (`|SpawnActorFromClass` \"/Game/Combat/BP_CombatShot.BP_CombatShot_C\" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) \"Muzzle\") _"
        + name
        + " (1.0 1.0 1.0)) \"AlwaysSpawn\" \"MultiplyWithRoot\" self null)"
    )


char_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = read(char_path)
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

shotgun = "\n".join(pellet("sg" + str(i), 2.4) for i in range(8))
new_fire = (
    "            (if (== (`self.WeaponSlot`) 3)\n"
    + shotgun
    + ")\n"
    + "            (if (== (`self.WeaponSlot`) 2)\n"
    + pellet("rv", 0.55)
    + ")\n"
    + "            (if (== (`self.WeaponSlot`) 4)\n"
    + pellet("rf", 0.38)
    + ")\n"
    + "            (if (== (`self.WeaponSlot`) 1)\n"
    + pellet("pistol", 0.32)
    + ")"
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
        (set `self.HandlingProfile` 1)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 0.35)
        (set `self.LeftGripX` 1.5)
        (set `self.LeftGripZ` 4.2))
      (if (== Slot 2)
        (set `self.GripX` 0.6)
        (set `self.GripY` 1.0)
        (set `self.GripZ` -0.4)
        (set `self.HandlingProfile` 2)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 0.35)
        (set `self.LeftGripX` 3.2)
        (set `self.LeftGripZ` 5.0))
      (if (== Slot 3)
        (set `self.GripX` 16.0)
        (set `self.GripY` 1.6)
        (set `self.GripZ` -1.8)
        (set `self.HandlingProfile` 3)
        (set `self.PelletCount` 8)
        (set `self.LeftHandIK` 1.0)
        (set `self.LeftGripX` 24.0)
        (set `self.LeftGripZ` 1.6))
      (if (== Slot 4)
        (set `self.GripX` 8.0)
        (set `self.GripY` 1.4)
        (set `self.GripZ` -1.4)
        (set `self.HandlingProfile` 3)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 1.0)
        (set `self.LeftGripX` 20.0)
        (set `self.LeftGripZ` 1.2))
      (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (`KismetMathLibrary.MakeVector` (`self.GripX`) (`self.GripY`) (`self.GripZ`)) false true)
      (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` 0.0) false true)'''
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
                    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0))))))))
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

# Fix tracer placement that canonicalized away Y/Z.
shot = read("/Game/Combat/BP_CombatShot")
shot = shot.replace(
    "(`SceneComponent.K2_SetRelativeLocation` _returnvalue_6 (`KismetMathLibrary.MakeVector` (* _returnvalue_3 0.5)) false true)",
    "(`SceneComponent.K2_SetRelativeLocation` _returnvalue_6 (`KismetMathLibrary.MakeVector` (* _returnvalue_3 0.5) 0.0 0.0) false true)",
)
shot = shot.replace(
    "(`SceneComponent.K2_SetRelativeRotation` _returnvalue_6 (`KismetMathLibrary.MakeRotator` 0.0 90.0) false true)",
    "(`SceneComponent.K2_SetRelativeRotation` _returnvalue_6 (`KismetMathLibrary.MakeRotator` 0.0 90.0 0.0) false true)",
)
write("/Game/Combat/BP_CombatShot", shot)

# Default director blood to Medium on the CDO and any placed instance.
director = a.load_asset("/Game/Combat/BP_CombatDirector")
try:
    u.get_default_object(director.generated_class()).set_editor_property("blood_level", 2)
except Exception as exc:
    log("cdo blood fail " + str(exc))
a.save_loaded_asset(director, False)

log("graphs3 done")
