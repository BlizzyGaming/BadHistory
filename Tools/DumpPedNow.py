"""Dump the live pedestrian graph after panic patches."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Pedestrians/BP_Pedestrian", "", False)).get_editor_property("dsl") or ""
Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()), "BP_Pedestrian_nowlive.txt").write_text(dsl, encoding="utf8")
u.log("M7PD len=" + str(len(dsl)) + " gated4=" + str(dsl.count("(<= (`self.ReactionCode`) 4)")) + " holdkeep=" + str("(<= (`self.CombatHold`) _returnvalue)" in dsl))
