"""Dump live hostile NPC graph."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Combat/BP_HostileNPC", "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "M7_Hostile_live.txt"
out.write_text(dsl, encoding="utf8")
u.log("M7HL len=" + str(len(dsl)) + " reload=" + str("Reload" in dsl) + " los=" + str("LineOfSightTo" in dsl) + " dead=" + str("bDead" in dsl))
