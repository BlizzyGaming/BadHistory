"""Inspect CR_WeaponHold left-hand IK links after the weight variable rebuild."""
import unreal as u

def log(msg):
    u.log("M7WL " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
log("rig=" + str(rig))
if not rig:
    raise RuntimeError("rig missing")
ctrl = rig.get_controller()
graph = ctrl.get_graph()
want = (
    "LeftHandIKSimple",
    "GetLeftHandWeight",
    "GetLeftHandGoal3",
    "LeftHandIK",
    "DebugHandL",
    "PBIK",
)
for n in graph.get_nodes():
    name = n.get_name()
    if name in want or "LeftHand" in name or "Weight" in name:
        log("node " + name + " class=" + n.get_class().get_name())
        for p in n.get_pins():
            srcs = []
            dsts = []
            try:
                for lp in p.get_linked_source_pins():
                    srcs.append(lp.get_pin_path())
            except Exception:
                pass
            try:
                for lp in p.get_linked_target_pins():
                    dsts.append(lp.get_pin_path())
            except Exception:
                pass
            if srcs or dsts or p.get_name() in ("Weight", "Effector", "ExecutePin", "Execute", "Value", "Transform", "Item"):
                log("  " + p.get_name() + " def=" + str(p.get_default_value())[:80] + " in=" + ",".join(srcs) + " out=" + ",".join(dsts))
try:
    for v in rig.get_asset_variables():
        name = str(v.get_editor_property("name"))
        if "LeftHand" in name or name == "ShouldDoIKTrace":
            log("var " + name + " default=" + str(v.get_editor_property("default_value")))
except Exception as exc:
    log("vars fail " + repr(exc)[:140])
log("done")
