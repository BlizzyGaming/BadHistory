"""Find a console command API and press E for conversation."""
import unreal as u

def log(msg):
    u.log("TALKPIE3 " + str(msg)[:1000])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
cands = [n for n in dir(u) if "console" in n.lower() or "kismet" in n.lower() or n.endswith("Library")]
log("cands=" + ",".join(cands[:60]))
for name in ["SystemLibrary", "KismetSystemLibrary", "GameplayStatics"]:
    log(name + "=" + str(hasattr(u, name)))
    if hasattr(u, name):
        log(name + " exec=" + str([m for m in dir(getattr(u, name)) if "console" in m.lower() or "command" in m.lower()]))

pressed = False
for lib_name in ["SystemLibrary", "GameplayStatics"]:
    if not hasattr(u, lib_name):
        continue
    lib = getattr(u, lib_name)
    if hasattr(lib, "execute_console_command"):
        try:
            lib.execute_console_command(world, "Input.+key E true", None)
            log("pressed via " + lib_name)
            pressed = True
            break
        except Exception as exc:
            log(lib_name + " FAIL " + repr(exc))
log("pressed=" + str(pressed))
