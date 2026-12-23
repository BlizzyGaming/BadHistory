"""List editor PIE and screenshot APIs. Does not start play."""
import unreal as u

def log(msg):
    u.log("PIEAPI " + str(msg)[:800])

for name in ["LevelEditorSubsystem", "UnrealEditorSubsystem", "EditorActorSubsystem"]:
    try:
        sub = u.get_editor_subsystem(getattr(u, name))
        log(name + " " + str(sub))
        log(name + " methods " + ",".join([n for n in dir(sub) if "play" in n.lower() or "pie" in n.lower() or "game" in n.lower() or "shot" in n.lower()]))
    except Exception as exc:
        log(name + " FAIL " + repr(exc))

log("HAS AutomationLibrary=" + str(hasattr(u, "AutomationLibrary")))
if hasattr(u, "AutomationLibrary"):
    log("AUTO " + ",".join([n for n in dir(u.AutomationLibrary) if "shot" in n.lower() or "screen" in n.lower()]))
log("HAS EditorLevelLibrary=" + str(hasattr(u, "EditorLevelLibrary")))
if hasattr(u, "EditorLevelLibrary"):
    log("ELL " + ",".join([n for n in dir(u.EditorLevelLibrary) if "play" in n.lower() or "game" in n.lower() or "pie" in n.lower()]))
log("dirty " + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
