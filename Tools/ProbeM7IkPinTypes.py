"""Dump TwoBoneIK pin types, getter links, and add a debug hand offset if needed."""
import unreal as u

def log(msg):
    u.log("M7PT " + str(msg))

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
log("pie=" + str(level.is_in_play_in_editor()))
rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()
for n in graph.get_nodes():
    if n.get_name() in ("LeftHandIK", "GetLeftHandWeight", "GetLeftHandGoal3", "PBIK"):
        log("node " + n.get_name() + " class=" + n.get_class().get_name())
        for p in n.get_pins():
            srcs = []
            try:
                for lp in p.get_linked_source_pins():
                    srcs.append(lp.get_pin_path())
            except Exception:
                pass
            cpp = ""
            try:
                cpp = str(p.get_cpp_type())
            except Exception:
                try:
                    cpp = str(p.get_editor_property("cpp_type"))
                except Exception:
                    pass
            if p.get_name() in ("ExecutePin", "Weight", "Value", "Effector", "Transform", "ItemA", "ItemB", "EffectorItem", "ItemALength", "ItemBLength") or srcs:
                log("  " + p.get_name() + " cpp=" + cpp + " def=" + str(p.get_default_value())[:70] + " in=" + ",".join(srcs))

# Add a debug ModifyTransforms after LeftHandIK to prove the graph can move hand_l.
has_dbg = False
for n in graph.get_nodes():
    if n.get_name() == "DebugHandL":
        has_dbg = True
if not has_dbg:
    node = None
    for path in ["/Script/ControlRig.RigUnit_ModifyTransforms", "/Script/ControlRig.RigUnit_SetTransform"]:
        try:
            node = ctrl.add_unit_node_from_struct_path(path, "ExecutePin" if "Modify" in path else "Execute", [860.0, 420.0], "DebugHandL", True, False)
            log("debug unit " + path + "=" + str(node))
            if node:
                break
        except Exception as exc:
            log("debug unit " + path + " fail " + repr(exc)[:140])
            try:
                node = ctrl.add_unit_node_from_struct_path(path, "Execute", [860.0, 420.0], "DebugHandL", True, False)
                log("debug unit Execute " + path + "=" + str(node))
                if node:
                    break
            except Exception as exc2:
                log("debug unit Execute fail " + repr(exc2)[:140])
    if node:
        for p in node.get_pins():
            log(" debug pin " + p.get_name() + " def=" + str(p.get_default_value())[:80])
        try:
            ctrl.add_link("LeftHandIK.ExecutePin", "DebugHandL.ExecutePin", True, False)
            log("linked debug execute")
        except Exception as exc:
            log("link debug fail " + repr(exc)[:140])

u.BlueprintEditorLibrary.compile_blueprint(rig)
u.EditorAssetLibrary.save_loaded_asset(rig, False)
log("done")
