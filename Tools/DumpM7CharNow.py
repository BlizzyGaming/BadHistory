import unreal as u
from pathlib import Path
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
b = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
(out / "BP_ThirdPersonCharacter_m7g2_live.txt").write_text(dsl, encoding="utf8")
bp = a.load_asset(path)
ok = b.compile_blueprint(bp)
u.log("M7L char len=" + str(len(dsl)) + " compile=" + str(ok) + " cone=" + str("GetAllActorsOfClass" in dsl and "0.94" in dsl) + " shot=" + str("BP_CombatShot" in dsl))
