"""Replace gated melee and firearm hit checks with range, facing, aim, and line of sight."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))

melee_old = '''        (bind (_outhit _returnvalue_8) (`KismetSystemLibrary.SphereTraceSingle` _returnvalue_4 (+ _returnvalue_4 (* (`self.GetActorForwardVector`) 145.0)) 38.0 "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
        (if _returnvalue_8
          (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
          (for _array_element _outactors
            (bind _asbp_hostile_npc (cast `/Game/Combat/BP_HostileNPC` _array_element))
            (if (and (< (`self.GetDistanceTo` _asbp_hostile_npc) 165.0) (> (`KismetMathLibrary.Dot_VectorVector` (`self.GetActorForwardVector`) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _asbp_hostile_npc))) 0.25))
              (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc 14.0 1)))
          (bind _outactors_2 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
          (for _array_element_2 _outactors_2
            (bind _asbp_pedestrian (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_2))
            (if (and (< (`self.GetDistanceTo` _asbp_pedestrian) 165.0) (> (`KismetMathLibrary.Dot_VectorVector` (`self.GetActorForwardVector`) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _asbp_pedestrian))) 0.25))
              (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian 12.0 1))))'''

melee_new = '''        (bind _pc (`GameplayStatics.GetPlayerController` 0))
        (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
        (for _array_element _outactors
          (bind _asbp_hostile_npc (cast `/Game/Combat/BP_HostileNPC` _array_element))
          (if (and (< (`self.GetDistanceTo` _asbp_hostile_npc) 165.0) (> (`KismetMathLibrary.Dot_VectorVector` (`self.GetActorForwardVector`) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _asbp_hostile_npc))) 0.25) (`Controller.LineOfSightTo` _pc _asbp_hostile_npc (0.0 0.0 0.0) false))
            (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc 14.0 1)))
        (bind _outactors_2 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
        (for _array_element_2 _outactors_2
          (bind _asbp_pedestrian (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_2))
          (if (and (< (`self.GetDistanceTo` _asbp_pedestrian) 165.0) (> (`KismetMathLibrary.Dot_VectorVector` (`self.GetActorForwardVector`) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation`) (`self.K2_GetActorLocation` _asbp_pedestrian))) 0.25) (`Controller.LineOfSightTo` _pc _asbp_pedestrian (0.0 0.0 0.0) false))
            (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian 12.0 1)))'''

gun_old = '''            (bind (_outhit_2 _returnvalue_10) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_3 _returnvalue_6 "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
            (if _returnvalue_10
              (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` _returnvalue_6) "AlwaysSpawn" "MultiplyWithRoot" self null)
              (bind _outactors_3 (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
              (for _array_element_3 _outactors_3
                (bind _asbp_hostile_npc_2 (cast `/Game/Combat/BP_HostileNPC` _array_element_3))
                (if (< (`self.GetDistanceTo` _asbp_hostile_npc_2) (`self.WeaponRange`))
                  (bind (_outhit_3 _returnvalue_11) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_3 (`self.K2_GetActorLocation` _asbp_hostile_npc_2) "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
                  (if (and _returnvalue_11 (< (`KismetMathLibrary.Vector_Distance` (`self.K2_GetActorLocation` _asbp_hostile_npc_2) _returnvalue_6) 90.0))
                    (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc_2 (`self.WeaponDamage`) 2))))
              (bind _outactors_4 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
              (for _array_element_4 _outactors_4
                (bind _asbp_pedestrian_2 (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_4))
                (if (< (`KismetMathLibrary.Vector_Distance` (`self.K2_GetActorLocation` _asbp_pedestrian_2) _returnvalue_6) 90.0)
                  (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian_2 (`self.WeaponDamage`) 2))))'''

gun_new = '''            (bind _pc2 (`GameplayStatics.GetPlayerController` 0))
            (bind _aimdir (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` _returnvalue_2)))
            (bind _cone (`KismetMathLibrary.SelectFloat` 0.82 0.94 (== (`self.WeaponSlot`) 3)))
            (bind _outactors_3 (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
            (for _array_element_3 _outactors_3
              (bind _asbp_hostile_npc_2 (cast `/Game/Combat/BP_HostileNPC` _array_element_3))
              (if (and (< (`self.GetDistanceTo` _asbp_hostile_npc_2) (`self.WeaponRange`)) (> (`KismetMathLibrary.Dot_VectorVector` _aimdir (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` _asbp_hostile_npc_2))) _cone) (`Controller.LineOfSightTo` _pc2 _asbp_hostile_npc_2 (0.0 0.0 0.0) false))
                (`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc_2 (`self.WeaponDamage`) 2)
                (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation` _asbp_hostile_npc_2)) "AlwaysSpawn" "MultiplyWithRoot" self null)))
            (bind _outactors_4 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
            (for _array_element_4 _outactors_4
              (bind _asbp_pedestrian_2 (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_4))
              (if (and (< (`self.GetDistanceTo` _asbp_pedestrian_2) (`self.WeaponRange`)) (> (`KismetMathLibrary.Dot_VectorVector` _aimdir (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` _asbp_pedestrian_2))) _cone) (`Controller.LineOfSightTo` _pc2 _asbp_pedestrian_2 (0.0 0.0 0.0) false))
                (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian_2 (`self.WeaponDamage`) 2)
                (`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation` _asbp_pedestrian_2)) "AlwaysSpawn" "MultiplyWithRoot" self null)))'''

u.log("M7HIT melee=" + str(melee_old in dsl) + " gun=" + str(gun_old in dsl))
if melee_old not in dsl or gun_old not in dsl:
    (out / "M7_Character_livecombat.txt").write_text(dsl, encoding="utf8")
    raise RuntimeError("attack markers missing")
dsl = dsl.replace(melee_old, melee_new, 1).replace(gun_old, gun_new, 1)
bp = a.load_asset(path)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "M7_Character_hitdetect.txt").write_text(canonical, encoding="utf8")
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7HIT compile=" + str(status) + " los=" + str("LineOfSightTo" in canonical) + " sphere=" + str("SphereTraceSingle" in canonical))
if not status:
    raise RuntimeError("compile failed")
