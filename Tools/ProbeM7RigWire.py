"""Inspect Control Rig links, pin defaults, and ABP Control Rig node pins."""
import unreal as u

def log(msg):
    u.log("M7RW " + str(msg))

a = u.EditorAssetLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()

# Sequence pins and links
for n in graph.get_nodes():
    name = n.get_name()
    if name in ("SequenceExecution", "PBIK", "FootTrace", "FootTrace_1", "LeftHandIK", "RigUnit_BeginExecution", "ModifyTransforms_1_1"):
        log("NODE " + name)
        try:
            for p in n.get_pins():
                log("  pin " + p.get_name() + " dir=" + str(p.get_direction()) + " def=" + str(p.get_default_value())[:80])
                try:
                    links = p.get_linked_target_pins()
                    for lp in links:
                        log("    link -> " + lp.get_pin_path())
                except Exception:
                    try:
                        links = p.get_linked_pins()
                        for lp in links:
                            log("    link -> " + lp.get_pin_path())
                    except Exception as exc:
                        log("    link fail " + repr(exc)[:80])
        except Exception as exc:
            log("  pins fail " + repr(exc))

# Hierarchy controls
hier = rig.get_hierarchy()
try:
    keys = hier.get_all_keys()
    for k in keys:
        if str(k.type).find("Control") >= 0 or "hand" in str(k.name).lower() or "Left" in str(k.name):
            log("key " + str(k.type) + " " + str(k.name))
except Exception as exc:
    log("keys fail " + repr(exc))
    log("hier dir=" + ",".join([n for n in dir(hier) if not n.startswith("_")])[:500])

# ABP Control Rig node
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("abp=" + str(abp))
bel = u.BlueprintEditorLibrary
try:
    graphs = bel.get_all_graphs(abp) if hasattr(bel, "get_all_graphs") else None
    log("graphs helper=" + str(graphs))
except Exception as exc:
    log("graphs fail " + repr(exc))

# Find anim graph nodes
try:
    ag = None
    for g in abp.get_animation_graphs() if hasattr(abp, "get_animation_graphs") else []:
        log("animgraph " + g.get_name())
        ag = g
except Exception as exc:
    log("animgraphs fail " + repr(exc))

# Iterate ubergraph / function graphs
try:
    for g in abp.ubergraph_pages:
        log("uber " + g.get_name() + " nodes=" + str(len(g.nodes)))
except Exception as exc:
    log("uber fail " + repr(exc))

try:
    for g in abp.function_graphs:
        log("func " + g.get_name())
except Exception as exc:
    log("func fail " + repr(exc))

# Anim blueprint generated class / anim graph via editor property
for prop in ["anim_graph", "animation_graph", "ubergraph_pages", "function_graphs"]:
    try:
        val = abp.get_editor_property(prop)
        log("prop " + prop + "=" + str(val)[:120])
    except Exception as exc:
        log("prop " + prop + " fail " + repr(exc)[:80])

# Find ControlRig nodes by iterating all objects
count = 0
for obj in u.ObjectIterator(u.AnimGraphNode_ControlRig):
    if obj.get_outer() and "ABP_Unarmed" in obj.get_outer().get_path_name():
        count += 1
        log("CR node " + obj.get_name() + " outer=" + obj.get_outer().get_path_name())
        try:
            log("  class=" + str(obj.get_editor_property("control_rig_asset_reference")))
        except Exception as exc:
            log("  asset ref fail " + repr(exc)[:80])
        try:
            pins = bel.list_all_pins(obj)
            for p in pins:
                log("  pin " + str(p))
        except Exception as exc:
            log("  list pins fail " + repr(exc)[:120])
            try:
                for p in obj.get_all_pins() if hasattr(obj, "get_all_pins") else []:
                    log("  pin2 " + str(p))
            except Exception as exc2:
                log("  pins2 fail " + repr(exc2)[:80])
log("cr nodes=" + str(count))

# Character grip vars
bp = a.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
if not bp:
    bp = a.load_asset("/Game/Blueprints/BP_ThirdPersonCharacter")
log("char bp=" + str(bp))
if bp:
    try:
        cdo = u.get_default_object(bp.generated_class())
        for name in ["grip_x", "grip_y", "grip_z", "left_hand_ik", "handling_profile", "weapon_slot", "left_grip"]:
            try:
                log("cdo " + name + "=" + str(cdo.get_editor_property(name)))
            except Exception as exc:
                log("cdo " + name + " fail " + repr(exc)[:60])
    except Exception as exc:
        log("cdo fail " + repr(exc))

log("done")
