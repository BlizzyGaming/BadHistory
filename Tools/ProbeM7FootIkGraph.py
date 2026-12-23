"""List FootIK Control Rig graph nodes and unit types."""
import unreal as u

def log(msg):
    u.log("M7FG " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK")
ctrl = rig.get_controller()
graph = None
try:
    graph = ctrl.get_graph()
    log("graph=" + str(graph))
except Exception as exc:
    log("graph fail " + repr(exc))
try:
    nodes = graph.get_nodes() if graph else []
    log("nodes=" + str(len(nodes)))
    for n in nodes:
        log(" node " + n.get_name() + " class=" + n.get_class().get_name())
except Exception as exc:
    log("nodes fail " + repr(exc))

# Unit node docs
for name in ["add_unit_node", "add_unit_node_from_struct_path", "add_link", "add_exposed_pin"]:
    fn = getattr(ctrl, name, None)
    log(name + " doc=" + str(getattr(fn, "__doc__", None))[:400])

# Hierarchy controller for adding a control
try:
    hctrl = rig.get_hierarchy_controller()
    log("hctrl=" + str(hctrl))
    log("hctrl dir=" + ",".join([n for n in dir(hctrl) if "control" in n.lower() or "add" in n.lower()][:40]))
except Exception as exc:
    log("hctrl fail " + repr(exc))

# ABP event graph DSL
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
try:
    dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "", False)).get_editor_property("dsl") or ""
    log("abp dsl len=" + str(len(dsl)))
    log("abp dsl head=" + dsl[:400].replace("\n", " | "))
except Exception as exc:
    log("abp dsl fail " + repr(exc)[:180])
log("done")
