"""Insert a left-hand IK Rig node into ABP_Unarmed and expose the weapon goal."""
import unreal as u
from pathlib import Path

def log(msg):
    u.log("M7WI " + str(msg))

bel = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = bel.find_graph(abp, "AnimGraph")
rig = a.load_asset("/Game/Combat/Rigs/IK_WeaponHands")

# Prefer Quinn skeleton for the player mesh.
mesh = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
ctrl = u.IKRigController.get_controller(rig)
log("set quinn=" + str(ctrl.set_skeletal_mesh(mesh)))
a.save_loaded_asset(rig, False)

existing = list(anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig))
log("existing ikrig=" + str(len(existing)))
node = existing[0] if existing else None
if node is None:
    created = False
    for ref in ["AnimGraphNode_IKRig", "IK Rig", "/Script/IKRigDeveloper.AnimGraphNode_IKRig"]:
        try:
            node = bel.create_node_from_reference(anim, ref, u.Vector2D(520.0, 180.0))
            log("create " + ref + "=" + str(node))
            if node:
                created = True
                break
        except Exception as exc:
            log("create " + ref + " fail " + repr(exc)[:200])
    if not created:
        # Search palette for an AnimGraph IK Rig entry.
        try:
            refs = bel.find_node_references(anim, "IK Rig")
            for item in refs:
                log("refitem " + str(item))
        except Exception as exc:
            log("refs fail " + repr(exc))
        raise RuntimeError("could not create IK Rig node")

inner = node.get_editor_property("node")
inner.set_editor_property("rig_definition_asset", rig)
node.set_editor_property("node", inner)
log("assigned rig=" + str(inner.get_editor_property("rig_definition_asset")))

def pin_info(n):
    rows = []
    for p in bel.list_all_pins(n):
        rows.append(str(p.get_pin_name()) + "/" + str(p.get_pin_direction()))
    return rows

log("ik pins=" + ",".join(pin_info(node)))
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
root = anim.get_graph_nodes_of_class(u.AnimGraphNode_Root)[0]
slot = anim.get_graph_nodes_of_class(u.AnimGraphNode_Slot)[0]
log("cr pins=" + ",".join(pin_info(cr)))
log("root pins=" + ",".join(pin_info(root)))
log("slot pins=" + ",".join(pin_info(slot)))

def find_pin(n, names, output):
    pins = bel.list_output_pins(n) if output else bel.list_input_pins(n)
    for p in pins:
        pname = str(p.get_pin_name())
        if pname in names or any(x.lower() in pname.lower() for x in names):
            return p
    return pins[0] if pins else None

cr_out = find_pin(cr, ["Pose", "Output"], True)
ik_in = find_pin(node, ["Source", "Pose"], False)
ik_out = find_pin(node, ["Pose", "Output"], True)
root_in = find_pin(root, ["Result", "Pose"], False)
log("cr_out=" + str(cr_out.get_pin_name() if cr_out else None))
log("ik_in=" + str(ik_in.get_pin_name() if ik_in else None))
log("ik_out=" + str(ik_out.get_pin_name() if ik_out else None))
log("root_in=" + str(root_in.get_pin_name() if root_in else None))

if cr_out and ik_in and ik_out and root_in:
    try:
        root_in.break_pin_links()
        log("broke root links")
    except Exception as exc:
        log("break fail " + repr(exc))
    log("connect cr->ik=" + str(cr_out.try_create_connection(ik_in)))
    log("connect ik->root=" + str(ik_out.try_create_connection(root_in)))
else:
    raise RuntimeError("missing pose pins")

# Expose goal pin if present
for p in bel.list_input_pins(node):
    log("ik input " + str(p.get_pin_name()) + " val=" + str(p.get_pin_value()))

ok = bel.compile_blueprint(abp)
a.save_loaded_asset(abp, False)
log("compile=" + str(ok))
log("ikrig count=" + str(len(anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig))))
Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\abp_ik_pins.txt").write_text(
    "ik=" + ",".join(pin_info(node)) + "\ncr=" + ",".join(pin_info(cr)) + "\nroot=" + ",".join(pin_info(root)),
    encoding="utf8",
)
if not ok:
    raise RuntimeError("ABP compile failed")
log("done")
