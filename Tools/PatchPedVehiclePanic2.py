"""Gate remaining vehicle elif reactions so they cannot cancel combat panic."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_Pedestrian"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
repls = [
    (
        "(elif (and (not _returnvalue_8) (< _returnvalue_4 1660.0) (> _returnvalue_7 235.0) (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` _returnvalue_6) (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_5 _returnvalue_2)) 0.79))",
        "(elif (and (<= (`self.ReactionCode`) 4) (not _returnvalue_8) (< _returnvalue_4 1660.0) (> _returnvalue_7 235.0) (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` _returnvalue_6) (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_5 _returnvalue_2)) 0.79))",
    ),
    (
        "(elif (and (not _returnvalue_8) (< _returnvalue_4 1550.0) (> (`self.LastHorn`) _returnvalue))",
        "(elif (and (<= (`self.ReactionCode`) 4) (not _returnvalue_8) (< _returnvalue_4 1550.0) (> (`self.LastHorn`) _returnvalue))",
    ),
    (
        "(elif (and _returnvalue_8 (< _returnvalue_4 118.0))",
        "(elif (and (<= (`self.ReactionCode`) 4) _returnvalue_8 (< _returnvalue_4 118.0))",
    ),
]
for old, new in repls:
    u.log("M7VP2 marker=" + str(old in dsl))
    if old not in dsl:
        raise RuntimeError("missing marker")
    dsl = dsl.replace(old, new, 1)
bp = a.load_asset(path)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or ""
Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()), "BP_Pedestrian_m7vp2.txt").write_text(canonical, encoding="utf8")
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7VP2 compile=" + str(status))
