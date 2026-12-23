"""Fix CombatShot traces so Camera-channel hitscan can damage pawns and respect cover."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7CT " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    (out / (path.split("/")[-1] + "_m7ct_src.txt")).write_text(source or "", encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7ct.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


SHOT_DSL = r'''(event `self.ReceiveBeginPlay`
  (bind _returnvalue (`self.GetOwner`))
  (bind _returnvalue_2 (`self.K2_GetActorLocation`))
  (`self.SetActorEnableCollision` false)
  (`self.SetActorTickInterval` 0.02)
  (set `self.LifeLeft` 0.14)
  (set `self.bResolved` false)
  (set `self.ShotRange` 4200.0)
  (set `self.ShotDamage` 18.0)
  (bind _asbp_third_person_character (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` _returnvalue))
  (if (`KismetSystemLibrary.IsValid` _asbp_third_person_character)
    (set `self.ShotRange` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponRange` _asbp_third_person_character))
    (set `self.ShotDamage` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponDamage` _asbp_third_person_character))
    (if (== (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _asbp_third_person_character) 3)
      (set `self.ShotDamage` (/ (`self.ShotDamage`) 8.0))))
  (bind _asbp_hostile_npc (cast `/Game/Combat/BP_HostileNPC` _returnvalue))
  (if (`KismetSystemLibrary.IsValid` _asbp_hostile_npc)
    (set `self.ShotRange` (`/Game/Combat/BP_HostileNPC.FireRange` _asbp_hostile_npc))
    (set `self.ShotDamage` (* 11.0 (`/Game/Combat/BP_HostileNPC.DamageScale` _asbp_hostile_npc))))
  (set `self.TraceEnd` (+ _returnvalue_2 (* (`self.GetActorForwardVector`) (`self.ShotRange`))))
  (if (`KismetSystemLibrary.IsValid` _asbp_third_person_character)
    (bind _cam (`GameplayStatics.GetPlayerCameraManager` 0))
    (bind _camloc (`PlayerCameraManager.GetCameraLocation` _cam))
    (bind _camrot (`PlayerCameraManager.GetCameraRotation` _cam))
    (bind _camend (+ _camloc (* (`KismetMathLibrary.GetForwardVector` _camrot) (`self.ShotRange`))))
    (bind (_camhit _camstruck) (`KismetSystemLibrary.LineTraceSingle` _camloc _camend "TraceTypeQuery2" false (`|MakeArray` _returnvalue) "None" true (struct) (struct) 0.0))
    (bind (_camblock _camoverlap _camtime _camdist _camloc2 _camimpact _camnorm _caminorm _camphys _camactor) (`GameplayStatics.BreakHitResult` _camhit))
    (if _camstruck
      (set `self.TraceEnd` _camimpact)
      (else
        (set `self.TraceEnd` _camend))))
  (bind (_outhit _returnvalue_4) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_2 (`self.TraceEnd`) "TraceTypeQuery2" false (`|MakeArray` _returnvalue) "None" true (struct) (struct) 0.0))
  (bind (_bblockinghit _binitialoverlap _time _distance _location _impactpoint _normal _impactnormal _physmat _hitactor) (`GameplayStatics.BreakHitResult` _outhit))
  (if _returnvalue_4
    (set `self.ImpactPoint` _impactpoint)
    (else
      (set `self.ImpactPoint` (`self.TraceEnd`))))
  (bind _span (`KismetMathLibrary.FMax` (`KismetMathLibrary.Vector_Distance` _returnvalue_2 (`self.ImpactPoint`)) 8.0))
  (bind _asbp_hostile_npc_2 (cast `/Game/Combat/BP_HostileNPC` _hitactor))
  (bind _asbp_pedestrian (cast `/Game/Pedestrians/BP_Pedestrian` _hitactor))
  (bind _asbp_third_person_character_2 (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` _hitactor))
  (if (and _returnvalue_4 (`KismetSystemLibrary.IsValid` _asbp_hostile_npc_2))
    (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc_2 (`self.ShotDamage`) 2)
    (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" _asbp_hostile_npc_2 null)
    (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Flesh.SW_Impact_Flesh" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.7 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
    (elif (and _returnvalue_4 (`KismetSystemLibrary.IsValid` _asbp_pedestrian))
      (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian (`self.ShotDamage`) 2)
      (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" _asbp_pedestrian null)
      (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Flesh.SW_Impact_Flesh" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.7 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
      (elif (and _returnvalue_4 (`KismetSystemLibrary.IsValid` _asbp_third_person_character_2) (!= _asbp_third_person_character_2 _returnvalue))
        (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _asbp_third_person_character_2 (`self.ShotDamage`) 2)
        (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" _asbp_third_person_character_2 null)
        (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Flesh.SW_Impact_Flesh" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.68 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
        (elif _returnvalue_4
          (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)
          (bind _pmname (`KismetSystemLibrary.GetObjectName` _physmat))
          (if (`KismetStringLibrary.Contains` _pmname "Wood" true false)
            (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalWood.M_DecalWood" (8.0 10.0 10.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) 10.0)
            (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Wood.SW_Impact_Wood" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
            (elif (`KismetStringLibrary.Contains` _pmname "Metal" true false)
              (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalMetal.M_DecalMetal" (8.0 9.0 9.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) 10.0)
              (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Metal.SW_Impact_Metal" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
              (elif (`KismetStringLibrary.Contains` _pmname "Glass" true false)
                (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalGlass.M_DecalGlass" (8.0 10.0 10.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) 8.0)
                (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Glass.SW_Impact_Glass" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
                (elif (`KismetStringLibrary.Contains` _pmname "Dirt" true false)
                  (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalDirt.M_DecalDirt" (8.0 12.0 12.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) 10.0)
                  (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Dirt.SW_Impact_Dirt" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
                  (elif (or (`KismetStringLibrary.Contains` _pmname "Asphalt" true false) (> (.z _impactnormal) 0.65))
                    (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalAsphalt.M_DecalAsphalt" (8.0 11.0 11.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) 10.0)
                    (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Asphalt.SW_Impact_Asphalt" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)
                    (else
                      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalConcrete.M_DecalConcrete" (8.0 10.0 10.0) (`self.ImpactPoint`) (`KismetMathLibrary.MakeRotFromZ` _impactnormal) 10.0)
                      (`GameplayStatics.PlaySoundAtLocation` "/Game/Combat/Audio/SW_Impact_Concrete.SW_Impact_Concrete" (`self.ImpactPoint`) (`self.K2_GetActorRotation`) 0.55 1.0 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self)))))))))))
  (bind _returnvalue_5 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (1.0 1.0 1.0))))
  (set `self.FlashMesh` _returnvalue_5)
  (`StaticMeshComponent.SetStaticMesh` _returnvalue_5 "/Engine/BasicShapes/Sphere.Sphere")
  (`SceneComponent.SetRelativeScale3D` _returnvalue_5 (0.035 0.035 0.035))
  (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_5 "NoCollision")
  (`PrimitiveComponent.SetMaterial` _returnvalue_5 0 "/Game/Combat/FX/M_MuzzleFlash.M_MuzzleFlash")
  (bind _returnvalue_6 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (1.0 1.0 1.0))))
  (set `self.TracerMesh` _returnvalue_6)
  (`StaticMeshComponent.SetStaticMesh` _returnvalue_6 "/Engine/BasicShapes/Cylinder.Cylinder")
  (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_6 "NoCollision")
  (`PrimitiveComponent.SetMaterial` _returnvalue_6 0 "/Game/Combat/FX/M_Tracer.M_Tracer")
  (`SceneComponent.K2_SetRelativeLocation` _returnvalue_6 (`KismetMathLibrary.MakeVector` (* _span 0.5) 0.0 0.0) false true)
  (`SceneComponent.K2_SetRelativeRotation` _returnvalue_6 (`KismetMathLibrary.MakeRotator` 0.0 90.0 0.0) false true)
  (`SceneComponent.SetRelativeScale3D` _returnvalue_6 (`KismetMathLibrary.MakeVector` 0.012 0.012 (/ _span 100.0)))
  (set `self.bResolved` true))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.LifeLeft` (- (`self.LifeLeft`) DeltaSeconds))
  (if (and (`KismetSystemLibrary.IsValid` (`self.FlashMesh`)) (< (`self.LifeLeft`) 0.05))
    (`SceneComponent.SetVisibility` (`self.FlashMesh`) false false))
  (if (<= (`self.LifeLeft`) 0.0)
    (`self.K2_DestroyActor`)))

(fn `UserConstructionScript`)
'''

write("/Game/Combat/BP_CombatShot", SHOT_DSL)
log("camera trace patch done")
