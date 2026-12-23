"""Store reload transfer on reload start and consume reserve when the reload finishes."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
bp = a.load_asset(path)
existing = [str(x).split(".")[-1] for x in b.list_member_variable_names(bp)]
if "ReloadTake" not in existing:
    b.add_member_variable(bp, "ReloadTake", b.get_basic_type_by_name("int"))
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    u.log("M7R3 added ReloadTake")
else:
    u.log("M7R3 have ReloadTake")

dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))

start_old = """      (set `self.Reloading` true)
      (set `self.ReloadUntil` (+ (`GameplayStatics.GetTimeSeconds`) (`self.ReloadTime`)))"""
start_new = """      (set `self.Reloading` true)
      (set `self.ReloadTake` (`KismetMathLibrary.Min` (- (`self.MagSize`) (`self.LoadedAmmo`)) (`self.ReserveAmmo`)))
      (set `self.ReloadUntil` (+ (`GameplayStatics.GetTimeSeconds`) (`self.ReloadTime`)))"""
done_old = """        (set `self.Reloading` false)
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_2))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_2))"""
done_new = """        (set `self.Reloading` false)
        (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) (`self.ReloadTake`)))
        (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) (`self.ReloadTake`)))"""
u.log("M7R3 start=" + str(start_old in dsl) + " done=" + str(done_old in dsl))
if start_old not in dsl or done_old not in dsl:
    raise RuntimeError("reload markers missing")
dsl = dsl.replace(start_old, start_new, 1).replace(done_old, done_new, 1)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or ""
(out / "M7_Character_postreload.txt").write_text(canonical or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or "", encoding="utf8")
status = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
live = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
u.log("M7R3 compile=" + str(status) + " take=" + str("ReloadTake" in live) + " canon=" + str(len(canonical)))
