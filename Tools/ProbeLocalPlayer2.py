"""Find LocalPlayer instances and Enhanced Input library helpers."""
import unreal as u

def log(msg):
    u.log("CAMLP2 " + str(msg)[:1200])

found = []
try:
    for obj in u.ObjectIterator(u.LocalPlayer):
        found.append(obj)
        log("LP " + str(obj))
except Exception as exc:
    log("iterator FAIL " + repr(exc))
log("count=" + str(len(found)))

if hasattr(u, "EnhancedInputLibrary"):
    log("EIL " + ",".join([n for n in dir(u.EnhancedInputLibrary) if not n.startswith("_")]))
else:
    log("no EnhancedInputLibrary")

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
for name in ["player_input", "PlayerInput"]:
    try:
        log(name + "=" + str(pc.get_editor_property(name)))
    except Exception as exc:
        log(name + " FAIL " + repr(exc))

if found:
    lp = found[0]
    subsystem = u.get_local_player_subsystem(lp, u.EnhancedInputLocalPlayerSubsystem)
    log("subsystem=" + str(subsystem))
log("done")
