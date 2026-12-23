"""Restore the LeftHandWeight getter link that the variable rebuild dropped."""
import unreal as u

def log(msg):
    u.log("M7RW " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()

getter = None
for n in graph.get_nodes():
    log("node " + n.get_name())
    if n.get_name() == "GetLeftHandWeight":
        getter = n
    if n.get_name() == "GetLeftHandGoal3":
        for p in n.get_pins():
            log("  goal pin " + p.get_name() + " def=" + str(p.get_default_value())[:80])

if getter is None:
    try:
        getter = ctrl.add_variable_node("LeftHandWeight", "float", None, True, "0.0", [420.0, 420.0], "GetLeftHandWeight", True, False)
        log("created getter=" + str(getter))
    except Exception as exc:
        log("create getter fail " + repr(exc)[:160])
        try:
            getter = ctrl.add_variable_node("LeftHandWeight", "float", None, True, "0.000000", unreal.Vector2D(420.0, 420.0), "GetLeftHandWeight", True, False)
            log("created getter2=" + str(getter))
        except Exception as exc2:
            log("create getter2 fail " + repr(exc2)[:160])

if getter:
    for p in getter.get_pins():
        log("  getter pin " + p.get_name() + " def=" + str(p.get_default_value())[:60])

try:
    ok = ctrl.add_link("GetLeftHandWeight.Value", "LeftHandIKSimple.Weight", True, False)
    log("link weight=" + str(ok))
except Exception as exc:
    log("link weight fail " + repr(exc)[:160])

# Keep the solver reading the current goal, not the initial pose.
for path, value in [
    ("GetLeftHandGoal3.bInitial", "False"),
    ("GetLeftHandGoal3.Space", "GlobalSpace"),
    ("LeftHandIKSimple.Weight", "0.000000"),
    ("DebugHandL.Weight", "0.000000"),
]:
    try:
        log("set " + path + "=" + str(ctrl.set_pin_default_value(path, value, True, True, False, False, True)))
    except Exception as exc:
        log("set " + path + " fail " + repr(exc)[:120])

for n in graph.get_nodes():
    if n.get_name() in ("LeftHandIKSimple", "GetLeftHandWeight", "GetLeftHandGoal3"):
        for p in n.get_pins():
            srcs = []
            try:
                for lp in p.get_linked_source_pins():
                    srcs.append(lp.get_pin_path())
            except Exception:
                pass
            if srcs or p.get_name() in ("Weight", "Effector", "Value", "bInitial", "Space", "Transform"):
                log("after " + n.get_name() + "." + p.get_name() + " def=" + str(p.get_default_value())[:70] + " in=" + ",".join(srcs))

ok = u.BlueprintEditorLibrary.compile_blueprint(rig)
u.EditorAssetLibrary.save_loaded_asset(rig, False)
log("compile=" + str(ok))
