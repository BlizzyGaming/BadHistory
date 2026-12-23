"""Keep shotgun pellet traces on each pellet direction instead of one camera point."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
path = "/Game/Combat/BP_CombatShot"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
old = """  (if (`KismetStringLibrary.Contains` _returnvalue_3 "BP_ThirdPersonCharacter" true)
    (bind (_outhit _returnvalue_8) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_5 _returnvalue_7 "TraceTypeQuery2" false (`|MakeArray` _returnvalue) "None" true (struct) (struct) 0.0))
    (if _returnvalue_8
      (set `self.TraceEnd` (`.ImpactPoint` (`GameplayStatics.BreakHitResult` _outhit)))
      (else
        (set `self.TraceEnd` _returnvalue_7))))
  (set `self.TraceEnd` (+ (`self.TraceEnd`) (* (`KismetMathLibrary.Normal` (- (`self.TraceEnd`) _returnvalue_2)) 18.0)))"""
new = """  (if (and (`KismetStringLibrary.Contains` _returnvalue_3 "BP_ThirdPersonCharacter" true) (!= (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _asbp_third_person_character) 3))
    (bind (_outhit _returnvalue_8) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_5 _returnvalue_7 "TraceTypeQuery2" false (`|MakeArray` _returnvalue) "None" true (struct) (struct) 0.0))
    (if _returnvalue_8
      (set `self.TraceEnd` (`.ImpactPoint` (`GameplayStatics.BreakHitResult` _outhit)))
      (else
        (set `self.TraceEnd` _returnvalue_7))))
  (if (and (`KismetStringLibrary.Contains` _returnvalue_3 "BP_ThirdPersonCharacter" true) (== (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _asbp_third_person_character) 3))
    (set `self.TraceEnd` (+ _returnvalue_2 (* (`self.GetActorForwardVector`) (`self.ShotRange`)))))
  (set `self.TraceEnd` (+ (`self.TraceEnd`) (* (`KismetMathLibrary.Normal` (- (`self.TraceEnd`) _returnvalue_2)) 18.0)))"""
if old not in dsl:
    u.log("M7SP missing camera block")
    (out / "BP_CombatShot_m7spread_fail.txt").write_text(dsl, encoding="utf8")
    raise RuntimeError("camera block not found")
dsl = dsl.replace(old, new, 1)
d.call_method("Write", (path, dsl, ""))
canonical = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7spread.txt").write_text(canonical, encoding="utf8")
bp = u.EditorAssetLibrary.load_asset(path)
ok = u.BlueprintEditorLibrary.compile_blueprint(bp)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.log("M7SP compile=" + str(ok) + " shotgun=" + str("WeaponSlot" in canonical and "3" in canonical))
if not ok:
    raise RuntimeError("compile failed")
