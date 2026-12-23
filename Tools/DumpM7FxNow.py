import unreal as u
from pathlib import Path
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
for path in ["/Game/Combat/BP_CombatFX", "/Game/Combat/BP_CombatShot"]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_m7g_live.txt")).write_text(dsl, encoding="utf8")
    u.log("M7L " + path + " len=" + str(len(dsl)))
