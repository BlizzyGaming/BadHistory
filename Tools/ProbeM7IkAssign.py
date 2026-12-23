"""Find IK Rig assignment fields and Blueprint editor graph helpers."""
import unreal as u

def log(msg):
    u.log("M7IA " + str(msg))

cdo = u.get_default_object(u.IKRigComponent)
try:
    log("ikc export=" + str(cdo.export_text())[:1500])
except Exception as exc:
    log("ikc export fail " + repr(exc))

log("bel=" + ",".join([n for n in dir(u.BlueprintEditorLibrary) if not n.startswith("_")]))

abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
for meth in ["AddNode", "AddAnimGraphNode", "CreateNode", "AllocateDefaultPins"]:
    try:
        anim.call_method(meth, ())
        log("anim " + meth + " ok")
    except Exception as exc:
        log("anim " + meth + " fail " + repr(exc)[:160])

# Existing ControlRig node export
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
try:
    log("cr export=" + str(cr.get_editor_property("node").export_text())[:800])
except Exception as exc:
    log("cr export fail " + repr(exc))

# Mesh post process
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
mesh = u.get_default_object(bp.generated_class()).get_editor_property("mesh")
for prop in ["override_post_process_anim_bp", "post_process_anim_blueprint", "disable_post_process_blueprint"]:
    try:
        log("mesh." + prop + "=" + str(mesh.get_editor_property(prop)))
    except Exception as exc:
        log("mesh." + prop + " fail")
log("done")
