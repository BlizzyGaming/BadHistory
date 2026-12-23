"""Keep dead pedestrian bodies when WalkRoute culls a resident."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_WalkRoute"


def log(msg):
    u.log("M7WR " + str(msg))


dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_WalkRoute_m7wr_before.txt").write_text(dsl, encoding="utf8")
if "bDead" in dsl:
    log("already patched")
else:
    old = """    (if (`KismetSystemLibrary.IsValid` (`self.Resident`))
      (if (and (> (`self.GetDistanceTo` (`self.Resident`) _returnvalue) (`self.CullRange`)) (not (`self.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` _returnvalue_4 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` (`self.Resident`)))) 0.15))
        (`self.K2_DestroyActor` (`self.Resident`))
        (set `self.Resident` null))
      (elif (< (`self.GetDistanceTo` _returnvalue) (`self.SpawnRange`))"""
    new = """    (if (`KismetSystemLibrary.IsValid` (`self.Resident`))
      (bind _asbp_pedestrian (cast `/Game/Pedestrians/BP_Pedestrian` (`self.Resident`)))
      (if (and (`KismetSystemLibrary.IsValid` _asbp_pedestrian) (`/Game/Pedestrians/BP_Pedestrian.bDead` _asbp_pedestrian))
        (set `self.Resident` null)
        (elif (and (> (`self.GetDistanceTo` (`self.Resident`) _returnvalue) (`self.CullRange`)) (not (`self.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` _returnvalue_4 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` (`self.Resident`)))) 0.15))
          (`self.K2_DestroyActor` (`self.Resident`))
          (set `self.Resident` null)))
      (elif (< (`self.GetDistanceTo` _returnvalue) (`self.SpawnRange`))"""
    if old not in dsl:
        raise RuntimeError("missing walkroute snippet")
    dsl = dsl.replace(old, new)
    (out / "BP_WalkRoute_m7wr_src.txt").write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / "BP_WalkRoute_m7wr.txt").write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed")
    log("wrote compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed")
