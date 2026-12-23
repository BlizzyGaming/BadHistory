"""Add combat HUD drawing to StreetHUD without breaking talk captions."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_StreetHUD"
src = r'''(event `self.ReceiveDrawHUD`
  (params (SizeX :type Integer) (SizeY :type Integer))
  (`parent.ReceiveDrawHUD` SizeX SizeY)
  (if (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetPlayerCharacter` 0))
    (bind _returnvalue (`GameplayStatics.GetActorOfClass` "/Game/Pedestrians/BP_Population.BP_Population_C"))
    (if (`KismetSystemLibrary.IsValid` _returnvalue)
      (bind _asbp_population (cast `/Game/Pedestrians/BP_Population` _returnvalue))
      (bind _caption (`/Game/Pedestrians/BP_Population.Caption` _asbp_population))
      (if (> (`KismetStringLibrary.Len` _caption) 0)
        (`self.DrawRect` (struct :`R` 0.025 :`G` 0.02 :`B` 0.035 :`A` 0.9) 32.0 112.0 (`KismetMathLibrary.SelectFloat` 590.0 220.0 (`KismetSystemLibrary.IsValid` (`/Game/Pedestrians/BP_Population.Speaker` _asbp_population))) 56.0)
        (`self.DrawRect` (struct :`R` 0.96 :`G` 0.55 :`B` 0.22 :`A` 1.0) 32.0 112.0 4.0 56.0)
        (`self.DrawText` _caption (struct :`R` 1.0 :`G` 0.9 :`B` 0.68 :`A` 1.0) 49.0 129.0 null 1.35)))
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
      (`self.DrawRect` (struct :`R` 0.7 :`G` 0.05 :`B` 0.05 :`A` 0.18) 0.0 0.0 SizeX SizeY))))

(fn `UserConstructionScript`
  (`parent.UserConstructionScript`))
'''
bp = a.load_asset(path)
d.call_method("Write", (path, src, ""))
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("HUD7 compile=" + str(status))
