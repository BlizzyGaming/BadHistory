"""Temporarily lengthen CombatShot life and print hit results for PIE diagnosis."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Combat/BP_CombatShot"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7dbg_before.txt").write_text(dsl, encoding="utf8")
dsl = dsl.replace("(set `self.LifeLeft` 0.14)", "(set `self.LifeLeft` 2.0)")
if "M7SHOTSPAWN" not in dsl:
    dsl = dsl.replace(
        "(event `self.ReceiveBeginPlay`",
        "(event `self.ReceiveBeginPlay`\n  (`KismetSystemLibrary.PrintString` \"M7SHOTSPAWN\" true true (struct) 2.0)",
    )
if "M7SHOTHIT" not in dsl:
    dsl = dsl.replace(
        "(if _returnvalue_8\n    (set `self.ImpactPoint` _impactpoint)",
        "(if _returnvalue_8\n    (`KismetSystemLibrary.PrintString` \"M7SHOTHIT\" true true (struct) 2.0)\n    (set `self.ImpactPoint` _impactpoint)",
    )
(out / "BP_CombatShot_m7dbg_src.txt").write_text(dsl, encoding="utf8")
bp = a.load_asset(path)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7dbg.txt").write_text(canonical, encoding="utf8")
ok = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7DBG write compile=" + str(ok) + " len=" + str(len(canonical)) + " print=" + str("M7SHOTSPAWN" in canonical) + " life2=" + str("2.0" in canonical))
