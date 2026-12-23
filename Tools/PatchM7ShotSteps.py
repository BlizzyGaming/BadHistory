"""Add step prints to CombatShot BeginPlay to find where execution stops."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Combat/BP_CombatShot"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7steps_before.txt").write_text(dsl, encoding="utf8")
needle = "  (set `self.TraceEnd` (+ _returnvalue_2 (* (`self.GetActorForwardVector`) (`self.ShotRange`))))"
insert = (
    "  (`KismetSystemLibrary.PrintString` \"M7SHOTPRE\" true true (struct))\n"
    "  (set `self.TraceEnd` (`self.K2_GetActorLocation`))\n"
    "  (`KismetSystemLibrary.PrintString` \"M7SHOTLOC\" true true (struct))\n"
    + needle
)
if needle not in dsl:
    raise RuntimeError("trace end line missing")
if "M7SHOTPRE" not in dsl:
    dsl = dsl.replace(needle, insert)
(out / "BP_CombatShot_m7steps_src.txt").write_text(dsl, encoding="utf8")
bp = a.load_asset(path)
result = d.call_method("Write", (path, dsl, ""))
canonical = result.get_editor_property("dsl") or ""
(out / "BP_CombatShot_m7steps.txt").write_text(canonical, encoding="utf8")
ok = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("M7STEP compile=" + str(ok) + " pre=" + str("M7SHOTPRE" in canonical) + " loc=" + str("M7SHOTLOC" in canonical))
