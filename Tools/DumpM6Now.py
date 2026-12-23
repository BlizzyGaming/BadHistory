"""Read current Milestone 6 graphs after the lane rebuild."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
b = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary

def log(msg):
    u.log("M6D " + str(msg))

for path, name in [
    ("/Game/Pedestrians/BP_CityMode", "BP_CityMode_now.txt"),
    ("/Game/Pedestrians/BP_Pedestrian", "BP_Pedestrian_now.txt"),
    ("/Game/Traffic/BP_TrafficManager", "BP_TrafficManager_now.txt"),
    ("/Game/Traffic/BP_TrafficCar", "BP_TrafficCar_now.txt"),
]:
    bp = a.load_asset(path)
    status = b.compile_blueprint(bp)
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
    (out / name).write_text(dsl or "", encoding="utf8")
    log(name + " compile=" + str(status) + " len=" + str(len(dsl or "")))
    log(name + " traffic=" + str("BP_TrafficManager" in (dsl or "") or "BP_TrafficCar" in (dsl or "")))
    log(name + " next2=" + str("Next2" in (dsl or "")))
    log(name + " inline=" + str("VSize` (`self.DangerPoint`)" in (dsl or "") or "VSize (`self.DangerPoint`)" in (dsl or "")))

log("done")
