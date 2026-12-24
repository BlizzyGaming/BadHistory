import unreal as u
from pathlib import Path
from collections import Counter
import hashlib

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
cache = root/"Saved/Strip76"
def log(x):
    u.log("S76 "+str(x))

log(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name())
log([str(p) for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
log(Counter(str(a.get_folder_path()) for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()))
log(hashlib.sha256((root/"Content/LasVegas/Maps/L_LasVegas_Prototype.umap").read_bytes()).hexdigest())
log([name for name in dir(u) if "InstancedStaticMeshActor" in name])
log([name for name in dir(u.Actor) if "component" in name])
dsl = u.get_default_object(u.load_class(None,"/Script/BlueprintToolsets.BlueprintDslToolset"))
for path in ("Vehicles/BP_VegasMode","Pedestrians/BP_CityMode","Pedestrians/BP_Population","Traffic/BP_TrafficManager"):
    text = dsl.call_method("Read",("/Game/"+path,"",False)).get_editor_property("dsl")
    (cache/(path.split("/")[-1]+".txt")).write_text(text,encoding="utf8")
log("audit done")
