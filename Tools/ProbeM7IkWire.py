"""Inspect the created TwoBoneIK node, AnimGraph pins, and existing mannequin rigs."""
import unreal as u

def log(msg):
    u.log("M7IW " + str(msg))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = None
for g in abp.get_animation_graphs():
    if g.get_name() == "AnimGraph":
        anim = g
        break

for cls_name in [
    "AnimGraphNode_Root",
    "AnimGraphNode_Slot",
    "AnimGraphNode_TwoBoneIK",
    "AnimGraphNode_LocalToComponentSpace",
    "AnimGraphNode_ComponentToLocalSpace",
    "AnimGraphNode_ControlRig",
]:
    cls = getattr(u, cls_name)
    nodes = anim.get_graph_nodes_of_class(cls)
    log(cls_name + " count=" + str(len(nodes)))
    for n in nodes:
        log(" node " + n.get_name())
        for prop in [
            "node", "ik_bone", "effector_location", "joint_target_location", "alpha",
            "effector_location_space", "joint_target_location_space", "start_bone",
            "control_rig_class", "pins",
        ]:
            try:
                log("  " + prop + "=" + str(n.get_editor_property(prop)))
            except Exception:
                pass
        try:
            inner = n.get_editor_property("node")
            log("  inner=" + str(inner))
            log("  inner dir=" + ",".join([x for x in dir(inner) if not x.startswith("_")][:80]))
            for ip in ["ik_bone", "effector_target", "joint_target", "alpha", "effector_location_space", "joint_target_location_space", "b_allow_stretching"]:
                try:
                    log("  inner." + ip + "=" + str(inner.get_editor_property(ip) if hasattr(inner, "get_editor_property") else getattr(inner, ip)))
                except Exception as exc:
                    log("  inner." + ip + " fail " + repr(exc))
        except Exception as exc:
            log("  inner fail " + repr(exc))
        try:
            pins = n.get_editor_property("pins")
            log("  pins=" + str(len(pins)))
        except Exception as exc:
            log("  pins fail " + repr(exc))
        for meth in ["get_pins", "find_pin", "allocate_default_pins", "reconstruct_node"]:
            log("  has " + meth + "=" + str(hasattr(n, meth)))

# Schema
try:
    schema = anim.get_schema() if hasattr(anim, "get_schema") else None
    log("schema=" + str(schema))
except Exception as exc:
    log("schema fail " + repr(exc))
log("anim has schema attr=" + str(hasattr(anim, "schema")))
try:
    log("schema class=" + str(anim.get_editor_property("schema")))
except Exception as exc:
    log("schema prop fail " + repr(exc))

# Control rigs
for path in [
    "/Game/Characters/Mannequins/Rigs/CR_Mannequin_Body",
    "/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK",
    "/Game/Characters/Mannequins/Rigs/CR_Mannequin_Procedural",
]:
    rig = u.EditorAssetLibrary.load_asset(path)
    log("rig " + path + "=" + str(rig) + " class=" + str(rig.get_class().get_name() if rig else None))
    if rig:
        log("  methods=" + ",".join([n for n in dir(rig) if "control" in n.lower() or "bone" in n.lower() or "hier" in n.lower()][:40]))
        try:
            log("  generated=" + str(rig.generated_class() if hasattr(rig, "generated_class") else None))
        except Exception as exc:
            log("  generated fail " + repr(exc))

# Solver classes
for name in [
    "IKRigFBIKSolver",
    "IKRig_FBIKSolver",
    "IKRig_LimbSolver",
    "IKRigLimbSolver",
    "IKRigBodyMoverSolver",
    "IKRig_SetTransform",
    "IKRigPBIKSolver",
    "FullBodyIKSolver",
]:
    log(name + "=" + str(hasattr(u, name)))

# Character add component feasibility
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
log("char=" + str(bp))
try:
    names = u.BlueprintEditorLibrary.get_blueprint_variable_names(bp)
    log("has LeftHandIK=" + str(any("LeftHand" in str(n) or "left_hand" in str(n).lower() for n in names)))
except Exception as exc:
    log("vars fail " + repr(exc))

# Compile ABP after node create
ok = u.BlueprintEditorLibrary.compile_blueprint(abp)
log("abp compile=" + str(ok))
log("done")
