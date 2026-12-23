"""Remove temporary Milestone 6 playtest assets and confirm the prototype is clean."""
import os
import unreal as u

a = u.EditorAssetLibrary
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
folder = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Content\Developers\TrafficQA"


def log(msg):
    u.log("TCLEAN " + str(msg))


for name in ["Play", "TEMP_Traffic"]:
    path = "/Game/Developers/TrafficQA/" + name
    exists = a.does_asset_exist(path)
    log("asset " + path + " exists=" + str(exists))
    if exists:
        log("delete " + str(a.delete_asset(path)))

world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
removed = 0
for actor in list(actors.get_all_level_actors()):
    if "TEMP_Traffic" in actor.get_class().get_name():
        actors.destroy_actor(actor)
        removed += 1
log("prototype_probe_removed " + str(removed))
if removed:
    u.EditorLoadingAndSavingUtils.save_map(world, "/Game/LasVegas/Maps/L_LasVegas_Prototype")

if os.path.isdir(folder):
    for fname in os.listdir(folder):
        full = os.path.join(folder, fname)
        try:
            os.remove(full)
            log("removed file " + fname)
        except Exception as exc:
            log("file fail " + fname + " " + repr(exc))
    try:
        os.rmdir(folder)
        log("removed TrafficQA folder")
    except Exception as exc:
        log("folder fail " + repr(exc))

log("done")
