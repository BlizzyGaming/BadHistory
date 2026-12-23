"""Try creating an AnimGraph TwoBoneIK node and inspect Control Rig bone parents."""
import unreal as u

def log(msg):
    u.log("M7TB " + str(msg))

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
log("pie=" + str(level.is_in_play_in_editor()))
bel = u.BlueprintEditorLibrary
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]

# Bone parents
mesh = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
if not mesh:
    mesh = u.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
log("mesh=" + str(mesh))
skel = None
try:
    skel = mesh.get_editor_property("skeleton")
except Exception as exc:
    log("skel fail " + repr(exc)[:80])
log("skel=" + str(skel))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
hier = rig.get_hierarchy()
for bone in ["upperarm_l", "lowerarm_l", "hand_l"]:
    key = u.RigElementKey()
    key.set_editor_property("type", u.RigElementType.BONE)
    key.set_editor_property("name", bone)
    try:
        parent = hier.get_first_parent(key) if hasattr(hier, "get_first_parent") else None
        log("bone " + bone + " parent=" + str(parent))
    except Exception as exc:
        log("parent " + bone + " fail " + repr(exc)[:100])

# Try AnimGraph TwoBoneIK creation with Vector2D
for ref in [
    "AnimGraphNode_TwoBoneIK",
    "/Script/AnimGraph.AnimGraphNode_TwoBoneIK",
    "TwoBoneIK",
    "Two Bone IK",
]:
    try:
        node = bel.create_node_from_reference(anim, ref, u.Vector2D(520.0, 180.0))
        log("create " + ref + "=" + str(node))
    except Exception as exc:
        log("create " + ref + " fail " + repr(exc)[:180])

try:
    refs = bel.find_node_references(anim, "TwoBoneIK")
    log("refs TwoBoneIK count search")
    # print a few palette names
    text = str(refs)
    log(text[:500])
except Exception as exc:
    log("refs fail " + repr(exc)[:120])

log("twobone count=" + str(len(anim.get_graph_nodes_of_class(u.AnimGraphNode_TwoBoneIK)) if hasattr(u, "AnimGraphNode_TwoBoneIK") else "noclass"))
log("done")
