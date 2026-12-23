"""Add temporary CombatShot prints to find why clustered shotgun hits deal no damage."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Combat/BP_CombatShot"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7dbg2_before.txt").write_text(dsl, encoding="utf8")
if "M7SHOTDBG" in dsl:
    u.log("M7SD already present")
else:
    needle = "(bind _returnvalue_10 (`KismetSystemLibrary.GetObjectName` _hitactor))"
    insert = needle + '''
  (`KismetSystemLibrary.PrintString` "M7SHOTDBG" true true (struct))
  (`KismetSystemLibrary.PrintString` _returnvalue_3 true true (struct))
  (`KismetSystemLibrary.PrintString` _returnvalue_10 true true (struct))'''
    if needle not in dsl:
        raise RuntimeError("hit name marker missing")
    dsl = dsl.replace(needle, insert, 1)
    d.call_method("Write", (path, dsl, ""))
    canonical = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / "BP_CombatShot_m7dbg2.txt").write_text(canonical, encoding="utf8")
    ok = b.compile_blueprint(a.load_asset(path))
    a.save_loaded_asset(a.load_asset(path), False)
    u.log("M7SD compile=" + str(ok) + " dbg=" + str("M7SHOTDBG" in canonical))
    if not ok:
        raise RuntimeError("compile failed")
