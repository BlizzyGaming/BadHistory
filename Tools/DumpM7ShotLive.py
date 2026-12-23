import unreal as u
from pathlib import Path
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Combat/BP_CombatShot", "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
(out / "BP_CombatShot_m7live.txt").write_text(dsl, encoding="utf8")
u.log("M7LIVE len=" + str(len(dsl)) + " pre=" + str("M7SHOTPRE" in dsl) + " spawn=" + str("M7SHOTSPAWN" in dsl) + " end=" + str("M7SHOTEND" in dsl))
