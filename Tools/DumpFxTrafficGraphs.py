"""Dump live CombatFX and traffic combat reaction graph snippets."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
b = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
fx = d.call_method("Read", ("/Game/Combat/BP_CombatFX", "", False)).get_editor_property("dsl") or ""
car = d.call_method("Read", ("/Game/Traffic/BP_TrafficCar", "", False)).get_editor_property("dsl") or ""
(out / "M7_CombatFX_live.txt").write_text(fx, encoding="utf8")
idx = car.find("CombatReactUntil")
(out / "M7_TrafficCombat_live.txt").write_text(car[max(0, idx - 500): idx + 900], encoding="utf8")
fx_bp = a.load_asset("/Game/Combat/BP_CombatFX")
u.log("M7FG fx vars=" + ",".join([str(x).split(".")[-1] for x in b.list_member_variable_names(fx_bp)]))
u.log("M7FG fx lifeleft=" + str("LifeLeft" in fx) + " combat=" + str("CombatReactUntil" in car) + " idx=" + str(idx))
