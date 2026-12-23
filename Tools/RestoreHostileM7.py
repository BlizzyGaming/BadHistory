import unreal as u
from pathlib import Path

path = "/Game/Combat/BP_HostileNPC"
src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\BP_HostileNPC_restore.txt").read_text(encoding="utf-8")
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
b = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary
result = d.call_method("Write", (path, src, ""))
canonical = result.get_editor_property("dsl") or ""
Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\BP_HostileNPC_m7p.txt").write_text(canonical, encoding="utf-8")
bp = a.load_asset(path)
ok = b.compile_blueprint(bp)
a.save_loaded_asset(bp, False)
u.log("RESTORE hostile compile=" + str(ok) + " len=" + str(len(canonical)))
