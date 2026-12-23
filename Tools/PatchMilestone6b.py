"""Make pedestrian step-aside use the current AI-car DangerPoint on the same tick."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M6P2 " + str(msg))


path = "/Game/Pedestrians/BP_Pedestrian"
ped = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
old = "(`AIController.MoveToLocation` _asaicontroller (+ _returnvalue_2 (* (`KismetMathLibrary.SelectVector` (* _returnvalue_10 (`KismetMathLibrary.SelectFloat` 1.0 -1.0 (> (`KismetMathLibrary.Dot_VectorVector` _returnvalue_10 _returnvalue_9) 0.0))) _returnvalue_9 (== (`self.ReactionCode`) 3)) (`KismetMathLibrary.SelectFloat` 550.0 165.0 (> (`self.ReactionCode`) 1)))) 30.0 false true true false null true)"
threat = "(`KismetMathLibrary.GetDirectionUnitVector` (`KismetMathLibrary.SelectVector` (`self.DangerPoint`) _returnvalue_5 (or (> (`self.ImpactUntil`) _returnvalue) (> (`KismetMathLibrary.VSize` (`self.DangerPoint`)) 1.0))) _returnvalue_2)"
new = "(`AIController.MoveToLocation` _asaicontroller (+ _returnvalue_2 (* (`KismetMathLibrary.SelectVector` (* _returnvalue_10 (`KismetMathLibrary.SelectFloat` 1.0 -1.0 (> (`KismetMathLibrary.Dot_VectorVector` _returnvalue_10 " + threat + ") 0.0))) " + threat + " (== (`self.ReactionCode`) 3)) (`KismetMathLibrary.SelectFloat` 550.0 165.0 (> (`self.ReactionCode`) 1)))) 30.0 false true true false null true)"
if old not in ped:
    raise RuntimeError("MoveToLocation reaction line not found")
ped = ped.replace(old, new, 1)
bp = a.load_asset(path)
result = d.call_method("Write", (path, ped, ""))
canonical = result.get_editor_property("dsl")
(out / "BP_Pedestrian_m6p2.txt").write_text(canonical, encoding="utf8")
status = b.compile_blueprint(bp)
assert a.save_loaded_asset(bp, False)
log("wrote pedestrian " + str(len(canonical)) + " compile=" + str(status))
log("inline_threat=" + str(threat in canonical or "DangerPoint" in canonical))
log("done")
