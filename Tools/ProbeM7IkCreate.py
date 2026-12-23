"""Probe whether AnimGraph IK nodes or Control Rig assets can be created from Python."""
import unreal as u

def log(msg):
    u.log("M7IKC " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = None
for g in abp.get_animation_graphs():
    if g.get_name() == "AnimGraph":
        anim = g
        break
log("anim=" + str(anim))
log("anim dir=" + ",".join([n for n in dir(anim) if not n.startswith("_")]))

# DSL read of AnimGraph
try:
    c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
    d = u.get_default_object(c)
    dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "AnimGraph", False))
    log("dsl read=" + str(dsl))
except Exception as exc:
    log("dsl read fail " + repr(exc))

# Try creating a TwoBoneIK node
try:
    node = u.new_object(u.AnimGraphNode_TwoBoneIK, anim)
    log("new TwoBoneIK=" + str(node) + " class=" + str(node.get_class().get_name() if node else None))
except Exception as exc:
    log("new TwoBoneIK fail " + repr(exc))

try:
    node = u.AnimGraphNode_TwoBoneIK()
    log("ctor TwoBoneIK=" + str(node))
except Exception as exc:
    log("ctor TwoBoneIK fail " + repr(exc))

# Schema / graph editor helpers
for name in [
    "EdGraphSchema",
    "AnimationGraphSchema",
    "EdGraphSchema_K2",
    "BlueprintEditorLibrary",
    "AnimationBlueprintLibrary",
    "AnimBlueprintLibrary",
    "ControlRigBlueprint",
    "ControlRigBlueprintFactory",
    "ControlRigBlueprintEditorLibrary",
]:
    log(name + "=" + str(hasattr(u, name)))

if hasattr(u, "BlueprintEditorLibrary"):
    log("bel=" + ",".join([n for n in dir(u.BlueprintEditorLibrary) if "node" in n.lower() or "graph" in n.lower() or "var" in n.lower()]))

# Mesh bone APIs
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.mesh if pawn else None
    if mesh:
        log("mesh bone methods=" + ",".join([n for n in dir(mesh) if "bone" in n.lower() or "ik" in n.lower() or "socket" in n.lower()][:60]))
else:
    log("no pie world")

# Niagara factory
for name in ["NiagaraSystemFactoryNew", "NiagaraEditorLibrary", "NiagaraSystem"]:
    log(name + "=" + str(hasattr(u, name)))

log("done")
