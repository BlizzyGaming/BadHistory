"""Rewrite character reload completion using the exact live DSL text."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
(out / "M7_Character_prereload.txt").write_text(dsl, encoding="utf8")

old = """        (set `self.Reloading` false)
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_2))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_2))"""
new = """        (set `self.Reloading` false)
        (bind _reloadtake (`KismetMathLibrary.Min` (- (`self.MagSize`) (`self.LoadedAmmo`)) (`self.ReserveAmmo`)))
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _reloadtake))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _reloadtake))"""
u.log("M7R2 old_found=" + str(old in dsl) + " len=" + str(len(dsl)))
if old not in dsl:
    idx = dsl.find("(set `self.Reloading` false)")
    u.log("M7R2 idx=" + str(idx))
    (out / "M7_ReloadBlock.txt").write_text(dsl[max(0, idx - 80): idx + 400], encoding="utf8")
else:
    dsl = dsl.replace(old, new, 1)
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / "M7_Character_postreload.txt").write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    idx = canonical.find("(set `self.Reloading` false)")
    (out / "M7_ReloadBlock.txt").write_text(canonical[max(0, idx - 80): idx + 500], encoding="utf8")
    u.log("M7R2 compile=" + str(status) + " inner_min=" + str("MagSize" in canonical[canonical.find("ReloadUntil"):canonical.find("ReloadUntil") + 800] if "ReloadUntil" in canonical else "no"))
