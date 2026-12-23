"""Dump full IKRigComponent API and look for IK Rig AnimGraph nodes."""
import unreal as u
from pathlib import Path

def log(msg):
    u.log("M7IC2 " + str(msg))

cdo = u.get_default_object(u.IKRigComponent)
text = ",".join([n for n in dir(cdo) if not n.startswith("_")])
Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\ikcomp_dir.txt").write_text(text, encoding="utf8")
log("dirlen=" + str(len(text)))
for n in dir(cdo):
    if "rig" in n.lower() or "goal" in n.lower() or n.startswith("set_"):
        log("api " + n)

for name in [
    "AnimGraphNode_IKRig",
    "AnimGraphNode_RetargetPoseFromMesh",
    "IKRigProcessor",
    "IKRigComponent",
]:
    log(name + "=" + str(hasattr(u, name)))

# Try call_method SetIKRig
rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/IK_WeaponHands")
for meth in ["SetIKRig", "set_ik_rig", "SetIKRigAsset"]:
    try:
        cdo.call_method(meth, (rig,))
        log("call " + meth + " ok")
    except Exception as exc:
        log("call " + meth + " fail " + repr(exc)[:180])
log("done")
