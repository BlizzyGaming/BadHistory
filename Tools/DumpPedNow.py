import unreal as u
from pathlib import Path
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Pedestrians/BP_Pedestrian", "", False)).get_editor_property("dsl") or ""
(out / "BP_Pedestrian_live7now.txt").write_text(dsl, encoding="utf8")
u.log("DUMP ped " + str(len(dsl)))
ok = u.BlueprintEditorLibrary.compile_blueprint(u.EditorAssetLibrary.load_asset("/Game/Pedestrians/BP_Pedestrian"))
u.log("COMPILE ped " + str(ok))
