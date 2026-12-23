"""Extend the muzzle trace past the camera aim point so surface hits still register."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Combat/BP_CombatShot"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7over_before.txt").write_text(dsl, encoding="utf8")

# Remove temporary debug prints and restore short tracer life.
for line in [
    '  (`KismetSystemLibrary.PrintString` "M7SHOTDBG" true true (struct))\n',
    "  (`KismetSystemLibrary.PrintString` _returnvalue_3 true true (struct))\n",
    "  (`KismetSystemLibrary.PrintString` _returnvalue_10 true true (struct))\n",
]:
    dsl = dsl.replace(line, "")
dsl = dsl.replace("(set `self.LifeLeft` 1.2)", "(set `self.LifeLeft` 0.12)", 1)

old = '''  (bind (_outhit_2 _returnvalue_9) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_2 (`self.TraceEnd`) "TraceTypeQuery2" false (`|MakeArray` _returnvalue) "None" true (struct) (struct) 0.0))'''
new = '''  (set `self.TraceEnd` (+ (`self.TraceEnd`) (* (`KismetMathLibrary.Normal` (- (`self.TraceEnd`) _returnvalue_2)) 18.0)))
  (bind (_outhit_2 _returnvalue_9) (`KismetSystemLibrary.LineTraceSingle` _returnvalue_2 (`self.TraceEnd`) "TraceTypeQuery2" false (`|MakeArray` _returnvalue) "None" true (struct) (struct) 0.0))'''
if old not in dsl:
    raise RuntimeError("muzzle trace marker missing")
if "Normal" not in dsl or "18.0" not in dsl:
    dsl = dsl.replace(old, new, 1)

d.call_method("Write", (path, dsl, ""))
canonical = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7over.txt").write_text(canonical, encoding="utf8")
bp = a.load_asset(path)
ok = b.compile_blueprint(bp)
cdo = u.get_default_object(bp.generated_class())
cdo.set_editor_property("life_left", 0.12)
cdo.set_editor_property("shot_range", 7000.0)
a.save_loaded_asset(bp, False)
u.log("M7OV compile=" + str(ok) + " overshoot=" + str("18.0" in canonical) + " dbg=" + str("M7SHOTDBG" in canonical) + " life=" + str("0.12" in canonical))
if not ok:
    raise RuntimeError("compile failed")
