"""Keep blood mist visible long enough to read, while remaining short-lived."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Combat/BP_CombatFX"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
dsl = dsl.replace("(set `self.LifeLeft` 0.2)", "(set `self.LifeLeft` 0.38)", 1)
dsl = dsl.replace("(set `self.LifeLeft` 0.28)", "(set `self.LifeLeft` 0.48)", 1)
d.call_method("Write", (path, dsl, ""))
canonical = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatFX_m7life.txt").write_text(canonical, encoding="utf8")
bp = a.load_asset(path)
ok = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7FL compile=" + str(ok) + " blood=" + str("0.38" in canonical) + " high=" + str("0.48" in canonical))
if not ok:
    raise RuntimeError("compile failed")
