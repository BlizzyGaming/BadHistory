"""PIE only: measure the source animation before the left-arm solver."""
import unreal as u
from pathlib import Path
import runpy

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
probe = runpy.run_path(str(root / "Tools/CheckArmedPose.py"))
p,pc,key,hands,log = (probe[k] for k in ("p","pc","key","hands","log"))
def trial():
    for k in ("W","LeftControl","RightMouseButton"):
        key(k,False)
    yield 3
    for slot in (1,2,3,4):
        pc.set_control_rotation(u.Rotator(0,-5,125))
        p.set_actor_location(u.Vector(-1600,-3000,110),False,True)
        p.set_actor_rotation(u.Rotator(),False)
        p.call_method("SelectWeapon",(slot,))
        yield 3
        p.set_editor_property("left_hand_ik",0.0)
        yield 6
        log("source")
        hands()
        u.AutomationLibrary.take_high_res_screenshot(1600,900,str(root / f"MyProject/Saved/SourcePose{slot}.png"))
        yield 3
        pc.set_control_rotation(u.Rotator())
        key("W",True)
        yield 6
        hands()
        key("W",False)
        p.set_editor_property("left_hand_ik",float(slot>2))
        yield 3
    log("source done")
probe["start"](trial())
