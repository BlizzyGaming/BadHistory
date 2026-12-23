"""Find how to assign an IK Rig asset to IKRigComponent."""
import unreal as u

def log(msg):
    u.log("M7IC " + str(msg))

cdo = u.get_default_object(u.IKRigComponent)
log("dir=" + ",".join([n for n in dir(cdo) if not n.startswith("_")]))
for prop in [
    "ik_rig", "IKRig", "rig", "asset", "ik_rig_def", "ik_rig_definition",
    "definition", "preview_mesh", "goals", "ik_goals",
]:
    try:
        log(prop + "=" + str(cdo.get_editor_property(prop)))
    except Exception as exc:
        log(prop + " fail")

# Try assigning
rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/IK_WeaponHands")
for prop in ["ik_rig", "IKRig", "ik_rig_definition", "rig_definition"]:
    try:
        cdo.set_editor_property(prop, rig)
        log("set " + prop + " ok")
    except Exception as exc:
        log("set " + prop + " fail " + repr(exc)[:200])

# Goal struct
if hasattr(u, "IKRigGoal"):
    goal = u.IKRigGoal()
    log("goal dir=" + ",".join([n for n in dir(goal) if not n.startswith("_")]))
    try:
        log("goal dict=" + str(goal.to_dict()))
    except Exception as exc:
        log("goal dict fail " + repr(exc))
else:
    log("no IKRigGoal")

# Character mesh
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo_char = u.get_default_object(bp.generated_class())
try:
    mesh = cdo_char.get_editor_property("mesh")
    log("char mesh=" + str(mesh.get_editor_property("skeletal_mesh_asset") if mesh else None))
except Exception as exc:
    log("char mesh fail " + repr(exc))
log("done")
