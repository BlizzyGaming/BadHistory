"""Probe AnimGraph pin refresh and runtime Control Rig access."""
import unreal as u

def log(msg):
    u.log("M7RR " + str(msg))

a = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
log("cr methods=" + ",".join([n for n in dir(cr) if not n.startswith("_")]))
log("bel refresh=" + ",".join([n for n in dir(bel) if "refresh" in n.lower() or "recon" in n.lower() or "pin" in n.lower() or "node" in n.lower()]))

# Try editor utility reconstruct
for obj, label in [(cr, "cr"), (anim, "anim"), (abp, "abp")]:
    for meth in ["ReconstructNode", "AllocateDefaultPins", "PostPlacedNewNode", "RefreshNode"]:
        try:
            obj.call_method(meth, ())
            log(label + " " + meth + " ok")
        except Exception as exc:
            log(label + " " + meth + " fail " + repr(exc)[:100])

# Anim instance / control rig runtime APIs
log("animinst=" + ",".join([n for n in dir(u.AnimInstance) if "rig" in n.lower() or "control" in n.lower()]))
log("skel=" + ",".join([n for n in dir(u.SkeletalMeshComponent) if "rig" in n.lower() or "control" in n.lower() or "bone" in n.lower()][:40]))
for cls_name in ["ControlRig", "ControlRigComponent", "AnimInstance"]:
    cls = getattr(u, cls_name, None)
    log(cls_name + "=" + str(cls))

# PIE?
try:
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    log("pie world=" + str(world))
except Exception as exc:
    log("pie fail " + repr(exc)[:80])
    world = None

if world:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    log("pawn=" + str(pawn))
    if pawn:
        mesh = pawn.get_editor_property("mesh")
        inst = mesh.get_anim_instance()
        log("animinst inst=" + str(inst))
        log("inst methods=" + ",".join([n for n in dir(inst) if "rig" in n.lower() or "control" in n.lower()]))
        for meth in ["get_control_rig", "get_control_rigs", "get_linked_anim_graph_instance_by_tag"]:
            try:
                val = getattr(inst, meth)() if hasattr(inst, meth) else None
                log(meth + "=" + str(val))
            except Exception as exc:
                log(meth + " fail " + repr(exc)[:120])

# Compile warnings
try:
    bel.compile_blueprint(abp)
    log("abp status=" + str(abp.get_editor_property("status")))
except Exception as exc:
    log("compile fail " + repr(exc)[:80])

pins = bel.list_all_pins(cr)
log("pins=" + str(len(pins)))
for p in pins:
    log(" pin " + str(p.get_pin_name()))
log("done")
