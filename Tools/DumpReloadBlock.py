"""Dump the live character reload completion block."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "", False)).get_editor_property("dsl") or ""
idx = dsl.find("(and (`self.Reloading`) (>= ")
u.log("M7RB idx=" + str(idx))
snippet = dsl[max(0, idx - 80): idx + 650]
Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + "/M7_ReloadBlock.txt").write_text(snippet, encoding="utf8")
u.log("M7RB wrote snippet")
