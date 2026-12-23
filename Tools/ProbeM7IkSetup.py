"""Probe IK Rig factory signatures and Control Rig asset assignment."""
import unreal as u

def log(msg):
    u.log("M7IS " + str(msg))

factory = u.IKRigDefinitionFactory()
log("create doc=" + str(factory.create_new_ik_rig_asset.__doc__))
ctrl = u.IKRigController
for name in ["get_controller", "add_solver", "add_new_goal", "connect_goal_to_solver", "set_skeletal_mesh", "set_start_bone", "set_end_bone", "set_goal_bone"]:
    fn = getattr(ctrl, name, None)
    log(name + " doc=" + str(getattr(fn, "__doc__", None))[:500])

# Asset reference fields
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
node = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = node.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")
log("ref=" + str(ref))
try:
    log("ref dict=" + str(ref.to_dict()))
except Exception as exc:
    log("ref dict fail " + repr(exc))
try:
    log("ref dir=" + ",".join([n for n in dir(ref) if not n.startswith("_")]))
except Exception as exc:
    log("ref dir fail " + repr(exc))

# IKRigComponent CDO props
try:
    cdo = u.get_default_object(u.IKRigComponent)
    log("ikc cdo=" + str(cdo))
    log("ikc dir=" + ",".join([n for n in dir(cdo) if "rig" in n.lower() or "goal" in n.lower() or "mesh" in n.lower()]))
except Exception as exc:
    log("ikc cdo fail " + repr(exc))

# Mesh assets
for p in [
    "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
    "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple",
]:
    log("mesh " + p + "=" + str(u.EditorAssetLibrary.load_asset(p)))

# Character beginplay/tick snippets
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "", False)).get_editor_property("dsl") or ""
log("char has BeginPlay=" + str("ReceiveBeginPlay" in dsl))
log("char has IKRig=" + str("IKRig" in dsl))
log("done")
