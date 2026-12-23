"""Assign CR_WeaponHold to ABP_Unarmed and expose LeftHandWeight."""
import unreal as u

def log(msg):
    u.log("M7AS " + str(msg))

a = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()

log("add_variable_node doc=" + str(ctrl.add_variable_node.__doc__)[:500])
try:
    rig.set_blueprint_variable_instance_editable("LeftHandWeight", True)
except Exception as exc:
    log("editable fail " + repr(exc)[:80])

# Make public if API exists
for meth in ["set_blueprint_variable_expose_on_spawn"]:
    pass
try:
    # public flag is often toggled by re-adding; try change type keep public
    log("weight type=" + str(rig.get_member_variable_type("LeftHandWeight")))
except Exception as exc:
    log("weight type fail " + repr(exc)[:80])

# Recreate as public if needed
try:
    vars_ = rig.get_asset_variables()
    for v in vars_:
        name = str(v.get_editor_property("name") if hasattr(v, "get_editor_property") else v)
        if "LeftHandWeight" in name or "ShouldDoIKTrace" in name:
            log("var " + str(v)[:300])
except Exception as exc:
    log("vars fail " + repr(exc)[:120])

vnode = None
for args in [
    ("LeftHandWeight", "float", None, "0.0", True, u.Vector2D(200.0, 640.0), "GetLeftHandWeight", True, False),
    ("LeftHandWeight", "double", None, "0.0", True, u.Vector2D(200.0, 640.0), "GetLeftHandWeight", True, False),
    ("LeftHandWeight", "float", None, "", True, [200.0, 640.0], "GetLeftHandWeight", True, False),
]:
    try:
        vnode = ctrl.add_variable_node(*args)
        log("getter ok args=" + str(args[1]) + " node=" + str(vnode))
        if vnode:
            break
    except Exception as exc:
        log("getter fail " + str(args[1]) + " " + repr(exc)[:160])

if vnode:
    for p in vnode.get_pins():
        log(" weight pin " + p.get_name() + " dir=" + str(p.get_direction()))
    try:
        ok = ctrl.add_link("GetLeftHandWeight.Value", "LeftHandIK.Weight", True, False)
        log("link weight=" + str(ok))
    except Exception as exc:
        log("link weight fail " + repr(exc)[:160])
        try:
            ok = ctrl.add_link("GetLeftHandWeight.LeftHandWeight", "LeftHandIK.Weight", True, False)
            log("link weight2=" + str(ok))
        except Exception as exc2:
            log("link weight2 fail " + repr(exc2)[:160])

try:
    bel.compile_blueprint(rig)
    log("rig compiled")
except Exception as exc:
    log("rig compile fail " + repr(exc)[:160])
a.save_loaded_asset(rig, False)

abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")
text = "(BlueprintRigClass=\"/Script/ControlRig.ControlRigBlueprintGeneratedClass'/Game/Combat/Rigs/CR_WeaponHold.CR_WeaponHold_C'\",ControlRigAsset=None)"
try:
    ref.import_text(text)
    log("imported " + str(ref.export_text())[:300])
except Exception as exc:
    log("import fail " + repr(exc)[:160])

try:
    ref.set_editor_property("blueprint_rig_class", rig.generated_class())
    log("set blueprint_rig_class " + str(ref.export_text())[:300])
except Exception as exc:
    log("set blueprint_rig_class fail " + repr(exc)[:160])

try:
    inner.set_editor_property("control_rig_asset_reference", ref)
    cr.set_editor_property("node", inner)
    log("wrote assignment")
except Exception as exc:
    log("write assignment fail " + repr(exc)[:160])

try:
    bel.compile_blueprint(abp)
    log("abp compiled")
except Exception as exc:
    log("abp compile fail " + repr(exc)[:160])
a.save_loaded_asset(abp, False)

cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")
log("after " + str(ref.export_text())[:300])
pins = bel.list_all_pins(cr)
log("pins=" + str(len(pins)))
for p in pins:
    log(" pin " + str(p.get_pin_name()) + " type=" + str(p.get_pin_type_display_string()) + " val=" + str(p.get_pin_value())[:100])
log("done")
