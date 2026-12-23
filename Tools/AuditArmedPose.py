"""Read-only inspection of armed pose sources and the actual player's graph."""
import unreal as u

def log(x):
    u.log("ARM7 " + str(x))

load = u.EditorAssetLibrary.load_asset
base = "/Game/Characters/Mannequins/Anims/"
bp = load(base + "Unarmed/ABP_Unarmed")
bel = u.BlueprintEditorLibrary
graph = next(g for g in bp.get_animation_graphs() if g.get_name() == "AnimGraph")
log(u.get_default_object(bp.generated_class()).get_editor_property("root_motion_mode"))
for kind in ("Slot", "StateMachine", "ControlRig", "Root"):
    for node in graph.get_graph_nodes_of_class(getattr(u, "AnimGraphNode_" + kind)):
        log((node.get_name(), [(str(p.get_pin_name()), str(p.get_pin_direction())) for p in bel.list_all_pins(node)]))
pin = bel.list_all_pins(node)[0]
log([m for m in dir(pin) if "link" in m or "connect" in m])
for term in ("Layered blend", "Save Cached", "Use Cached", "Slot"):
    try:
        log(str(bel.find_node_references(graph, term))[:400])
    except Exception as ex:
        log(ex)
for family in ("Pistol", "Rifle"):
    for sub in ("MF_{}_Idle_ADS", "Walk/MF_{}_Walk_Fwd", "Jog/MF_{}_Jog_Fwd", "MM_{}_Fire", "MM_{}_Reload", "MM_{}_Equip"):
        seq = load(base + family + "/" + sub.format(family))
        log((seq.get_name(), round(seq.get_play_length(),3), *[str(seq.get_editor_property(k)) for k in ("enable_root_motion","force_root_lock","additive_anim_type")]))
rig = load("/Game/Combat/Rigs/CR_WeaponHold")
for node in rig.get_controller().get_graph().get_nodes():
    if node.get_name() in ("GetLeftHandGoal3","LeftHandIKSimple"):
        for p in node.get_pins():
            log((p.get_pin_path(),p.get_default_value()[:110],[q.get_pin_path() for q in p.get_linked_source_pins()]))
log([m for m in dir(seq) if any(x in m for x in ("data","track","controller"))])
log([m for m in dir(u) if "AnimationLibrary" in m or "AnimPose" in m])
log("audit done")
