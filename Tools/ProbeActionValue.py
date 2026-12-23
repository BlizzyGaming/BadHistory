"""Probe InputActionValue construction for continuous look injection."""
import unreal as u

def log(msg):
    u.log("IAV " + str(msg)[:900])

log("has=" + str(hasattr(u, "InputActionValue")))
if hasattr(u, "InputActionValue"):
    log("dir=" + ",".join([n for n in dir(u.InputActionValue) if not n.startswith("_")][:40]))
    for args in [(1.0,), (1.0, 0.0, 0.0), ()]:
        try:
            val = u.InputActionValue(*args)
            log("made " + str(args) + " " + str(val))
        except Exception as exc:
            log("make " + str(args) + " FAIL " + repr(exc))
log("done")
