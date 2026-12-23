"""Temporarily lengthen CombatShot life so traces can be sampled after firing."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Combat/BP_CombatShot"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
dsl = dsl.replace("(set `self.LifeLeft` 0.12)", "(set `self.LifeLeft` 1.2)", 1)
d.call_method("Write", (path, dsl, ""))
canonical = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7life.txt").write_text(canonical, encoding="utf8")
bp = a.load_asset(path)
ok = b.compile_blueprint(bp)
cdo = u.get_default_object(bp.generated_class())
cdo.set_editor_property("life_left", 1.2)
cdo.set_editor_property("shot_range", 7000.0)
a.save_loaded_asset(bp, False)
u.log("M7SL compile=" + str(ok) + " life=" + str("1.2" in canonical))
