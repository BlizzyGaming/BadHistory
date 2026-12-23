import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for path, name in [
    ("/Game/Combat/BP_CombatShot", "BP_CombatShot_m7live.txt"),
    ("/Game/Combat/BP_CombatFX", "BP_CombatFX_m7live.txt"),
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / name).write_text(dsl, encoding="utf8")
    u.log("M7DUMP " + name + " len=" + str(len(dsl)))
