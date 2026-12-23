import unreal as u
from pathlib import Path
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Combat/BP_HostileNPC", "", False)).get_editor_property("dsl") or ""
(out / "BP_HostileNPC_live7now.txt").write_text(dsl, encoding="utf8")
u.log("DUMP hostile " + str(len(dsl)))
