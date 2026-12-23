"""Probe IK Rig and Control Rig creation APIs outside PIE."""
import unreal as u

def log(msg):
    u.log("M7IR " + str(msg))

names = [
    "IKRigDefinition",
    "IKRigController",
    "IKRigDefinitionFactory",
    "IKRigBlueprint",
    "IKRigComponent",
    "IKRetargeter",
    "ControlRig",
    "ControlRigBlueprint",
    "ControlRigBlueprintFactory",
    "ControlRigComponent",
    "ControlRigBlueprintEditorLibrary",
    "AnimGraphNode_ControlRig",
    "AnimGraphNode_TwoBoneIK",
    "AnimationBlueprintLibrary",
    "AnimBlueprintFactory",
    "IKRigEditorLibrary",
]
for name in names:
    log(name + "=" + str(hasattr(u, name)))

if hasattr(u, "IKRigController"):
    log("ikctrl=" + ",".join([n for n in dir(u.IKRigController) if not n.startswith("_")][:80]))
if hasattr(u, "ControlRigComponent"):
    log("crc=" + ",".join([n for n in dir(u.ControlRigComponent) if "rig" in n.lower() or "control" in n.lower() or "goal" in n.lower()][:80]))
if hasattr(u, "IKRigComponent"):
    log("ikc=" + ",".join([n for n in dir(u.IKRigComponent) if not n.startswith("_")][:80]))

# Existing rigs
assets = u.EditorAssetLibrary.list_assets("/Game", True, False)
rigs = [p for p in assets if "IK" in p or "ControlRig" in p or "CR_" in p or "IK_" in p]
log("rig assets=" + str(len(rigs)))
for p in rigs[:40]:
    log("rig " + p)

# Try creating an IK Rig
if hasattr(u, "IKRigDefinitionFactory"):
    log("factory methods=" + ",".join([n for n in dir(u.IKRigDefinitionFactory) if not n.startswith("_")]))
try:
    factory = u.IKRigDefinitionFactory() if hasattr(u, "IKRigDefinitionFactory") else None
    log("factory obj=" + str(factory))
except Exception as exc:
    log("factory fail " + repr(exc))

# AnimGraph node creation after PIE
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
log("abp=" + str(abp))
if abp:
    anim = None
    for g in abp.get_animation_graphs():
        if g.get_name() == "AnimGraph":
            anim = g
            break
    try:
        node = u.new_object(u.AnimGraphNode_TwoBoneIK, anim)
        log("new TwoBoneIK=" + str(node))
        try:
            log("node props=" + ",".join([n for n in dir(node) if "ik" in n.lower() or "bone" in n.lower() or "alpha" in n.lower()][:40]))
        except Exception as exc:
            log("node props fail " + repr(exc))
    except Exception as exc:
        log("new TwoBoneIK fail " + repr(exc))
    try:
        c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
        d = u.get_default_object(c)
        dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "AnimGraph", False))
        log("anim dsl=" + str(dsl)[:500])
    except Exception as exc:
        log("anim dsl fail " + repr(exc))

log("done")
