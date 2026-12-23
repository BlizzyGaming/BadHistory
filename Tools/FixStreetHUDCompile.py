"""Repair StreetHUD DrawText integer pins and hide combat HUD while driving."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_StreetHUD"
src = r'''(event `self.ReceiveDrawHUD`
  (params (SizeX :type Integer) (SizeY :type Integer))
  (`parent.ReceiveDrawHUD` SizeX SizeY)
  (bind _asbp_third_person_character (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` (`GameplayStatics.GetPlayerCharacter` 0)))
  (if (and (`KismetSystemLibrary.IsValid` _asbp_third_person_character) (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.IsPlayerControlled` _asbp_third_person_character))
    (bind _returnvalue (`GameplayStatics.GetActorOfClass` "/Game/Pedestrians/BP_Population.BP_Population_C"))
    (if (`KismetSystemLibrary.IsValid` _returnvalue)
      (bind _asbp_population (cast `/Game/Pedestrians/BP_Population` _returnvalue))
      (bind _caption (`/Game/Pedestrians/BP_Population.Caption` _asbp_population))
      (if (> (`KismetStringLibrary.Len` _caption) 0)
        (`self.DrawRect` (struct :`R` 0.025 :`G` 0.02 :`B` 0.035 :`A` 0.9) 32.0 112.0 (`KismetMathLibrary.SelectFloat` 590.0 220.0 (`KismetSystemLibrary.IsValid` (`/Game/Pedestrians/BP_Population.Speaker` _asbp_population))) 56.0)
        (`self.DrawRect` (struct :`R` 0.96 :`G` 0.55 :`B` 0.22 :`A` 1.0) 32.0 112.0 4.0 56.0)
        (`self.DrawText` _caption (struct :`R` 1.0 :`G` 0.9 :`B` 0.68 :`A` 1.0) 49 129 null 1.35)))
    (`self.DrawRect` (struct :`R` 0.025 :`G` 0.02 :`B` 0.035 :`A` 0.72) 32.0 (- SizeY 78) 220.0 18.0)
    (`self.DrawRect` (struct :`R` 0.82 :`G` 0.18 :`B` 0.16 :`A` 0.95) 32.0 (- SizeY 78) (* 220.0 (/ (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Health` _asbp_third_person_character) (`KismetMathLibrary.FMax` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.MaxHealth` _asbp_third_person_character) 1.0))) 18.0)
    (`self.DrawText` "HEALTH" (struct :`R` 1.0 :`G` 0.9 :`B` 0.78 :`A` 1.0) 36 (- SizeY 104) null 1.05)
    (if (and (> (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _asbp_third_person_character) 0) (not (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Holstered` _asbp_third_person_character)))
      (`self.DrawText` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponName` _asbp_third_person_character) (struct :`R` 1.0 :`G` 0.82 :`B` 0.54 :`A` 1.0) (- SizeX 280) (- SizeY 108) null 1.2)
      (`self.DrawText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.LoadedAmmo` _asbp_third_person_character)) " / ") (`KismetStringLibrary.Conv_IntToString` (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ReserveAmmo` _asbp_third_person_character))) (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0) (- SizeX 280) (- SizeY 78) null 1.45)
      (if (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Reloading` _asbp_third_person_character)
        (`self.DrawText` "RELOADING" (struct :`R` 1.0 :`G` 0.72 :`B` 0.32 :`A` 1.0) (- SizeX 280) (- SizeY 48) null 1.1))
      (if (<= (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.LoadedAmmo` _asbp_third_person_character) 0)
        (`self.DrawText` "EMPTY" (struct :`R` 1.0 :`G` 0.35 :`B` 0.28 :`A` 1.0) (- (/ SizeX 2) 28) (+ (/ SizeY 2) 28) null 1.15)))
    (if (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Aiming` _asbp_third_person_character)
      (`self.DrawRect` (struct :`R` 1.0 :`G` 0.92 :`B` 0.7 :`A` 0.9) (- (/ SizeX 2) 2) (- (/ SizeY 2) 10) 4.0 20.0)
      (`self.DrawRect` (struct :`R` 1.0 :`G` 0.92 :`B` 0.7 :`A` 0.9) (- (/ SizeX 2) 10) (- (/ SizeY 2) 2) 20.0 4.0))
    (if (> (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.DamageFlash` _asbp_third_person_character) (`GameplayStatics.GetTimeSeconds`))
      (`self.DrawRect` (struct :`R` 0.7 :`G` 0.05 :`B` 0.05 :`A` 0.18) 0.0 0.0 (`KismetMathLibrary.Conv_IntToDouble` SizeX) (`KismetMathLibrary.Conv_IntToDouble` SizeY)))))

(fn `UserConstructionScript`
  (`parent.UserConstructionScript`))
'''
bp = a.load_asset(path)
result = d.call_method("Write", (path, src, ""))
canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()), "BP_StreetHUD_fixed.txt").write_text(canonical, encoding="utf8")
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7HUDFIX compile=" + str(status) + " len=" + str(len(canonical)))
