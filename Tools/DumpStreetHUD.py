"""Dump the live StreetHUD graph for compile repair."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Pedestrians/BP_StreetHUD", "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "BP_StreetHUD_nowlive.txt"
out.write_text(dsl, encoding="utf8")
u.log("M7HUD dump len=" + str(len(dsl)))
