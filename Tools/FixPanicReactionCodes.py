"""Correct gunfire and melee panic reaction codes."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_Pedestrian"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
old = "(`KismetMathLibrary.SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5 (> (`/Game/Combat/BP_CombatDirector.DangerKind`"
# The live form includes the director bind name after DangerKind.
count = dsl.count("(`KismetMathLibrary.SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5")
u.log("M7RC count=" + str(count))
dsl = dsl.replace(
    "(`KismetMathLibrary.SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_11) 1)) (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_11) 0))",
    "(`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` 5 6 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_11) 1)) 7 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_11) 0))",
)
dsl = dsl.replace(
    "(`KismetMathLibrary.SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_12) 1)) (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_12) 0))",
    "(`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` 5 6 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_12) 1)) 7 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _returnvalue_12) 0))",
)
if "SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5" in dsl:
    raise RuntimeError("reaction select replace incomplete")
bp = a.load_asset(path)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()), "BP_Pedestrian_m7rc.txt").write_text(canonical, encoding="utf8")
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7RC compile=" + str(status) + " fixed=" + str("SelectInt` 5 6" in canonical))
