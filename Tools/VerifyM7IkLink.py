"""Verify LeftHandWeight getter is still linked after the variable rebuild."""
import unreal as u

def log(msg):
    u.log("M7VL " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()
for n in graph.get_nodes():
    if n.get_name() in ("LeftHandIK", "GetLeftHandWeight", "GetLeftHandGoal3"):
        log("node " + n.get_name())
        for p in n.get_pins():
            srcs = []
            try:
                for lp in p.get_linked_source_pins():
                    srcs.append(lp.get_pin_path())
            except Exception:
                pass
            if srcs or p.get_name() in ("Weight", "Value", "ItemALength", "ItemBLength", "Effector"):
                log("  " + p.get_name() + " def=" + str(p.get_default_value())[:60] + " in=" + ",".join(srcs))
try:
    vars_ = rig.get_asset_variables()
    for v in vars_:
        name = str(v.get_editor_property("name"))
        if name in ("LeftHandWeight", "ShouldDoIKTrace"):
            log("var " + name + " public=" + str(v.get_editor_property("public")) + " default=" + str(v.get_editor_property("default_value")))
except Exception as exc:
    log("vars fail " + repr(exc)[:120])
log("done")
