"""Keep combat panic codes from being overwritten by vehicle reactions."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_Pedestrian"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
old = '''          (if (or (> (`self.ImpactUntil`) _returnvalue) (and (not _returnvalue_8) (< _returnvalue_4 1480.0) (> (- (`self.LastSpeed`) _returnvalue_7) 470.0)))
            (set `self.ReactionCode` 4)'''
new = '''          (if (and (<= (`self.ReactionCode`) 4) (or (> (`self.ImpactUntil`) _returnvalue) (and (not _returnvalue_8) (< _returnvalue_4 1480.0) (> (- (`self.LastSpeed`) _returnvalue_7) 470.0))))
            (set `self.ReactionCode` 4)'''
u.log("M7VP marker=" + str(old in dsl))
if old not in dsl:
    raise RuntimeError("vehicle overwrite marker missing")
dsl = dsl.replace(old, new, 1)
bp = a.load_asset(path)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()), "BP_Pedestrian_m7vp.txt").write_text(canonical, encoding="utf8")
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7VP compile=" + str(status) + " gated=" + str("(<= (`self.ReactionCode`) 4)" in canonical))
