"""Create an IK Rig AnimGraph node and inspect wiring options."""
import unreal as u

def log(msg):
    u.log("M7IN " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
log("anim dir=" + ",".join([n for n in dir(anim) if not n.startswith("_")]))

node = u.new_object(u.AnimGraphNode_IKRig, anim)
log("node=" + str(node))
try:
    inner = node.get_editor_property("node")
    log("inner=" + str(inner))
    try:
        log("inner dict=" + str(inner.to_dict()))
    except Exception as exc:
        log("inner dict fail " + repr(exc))
    log("inner dir=" + ",".join([n for n in dir(inner) if not n.startswith("_")]))
except Exception as exc:
    log("inner fail " + repr(exc))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/IK_WeaponHands")
for prop in ["rig_definition", "ik_rig", "ik_rig_asset", "rig"]:
    try:
        inner.set_editor_property(prop, rig)
        log("set inner." + prop + " ok")
    except Exception as exc:
        log("set inner." + prop + " fail " + repr(exc)[:160])
    try:
        node.set_editor_property(prop, rig)
        log("set node." + prop + " ok")
    except Exception as exc:
        log("set node." + prop + " fail " + repr(exc)[:160])

# Graph pin helpers
for meth in ["GetGraphNodesOfClass", "get_nodes", "Nodes"]:
    log("anim has " + meth)

# Schema classes
for name in ["AnimationGraphSchema", "EdGraphSchema", "AnimationCustomTransitionSchema"]:
    log(name + "=" + str(hasattr(u, name)))

ok = u.BlueprintEditorLibrary.compile_blueprint(abp)
log("compile=" + str(ok))
nodes = anim.get_graph_nodes_of_class(u.AnimGraphNode_IKRig)
log("ikrig nodes=" + str(len(nodes)))
log("done")
