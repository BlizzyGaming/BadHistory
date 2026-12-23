"""Fix TwoBoneIK lengths, default weight, and try to expose ABP Control Rig pins."""
import unreal as u

def log(msg):
    u.log("M7FS " + str(msg))

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
log("pie=" + str(level.is_in_play_in_editor()))
a = u.EditorAssetLibrary
bel = u.BlueprintEditorLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()

def setdef(path, value):
    try:
        ok = ctrl.set_pin_default_value(path, value, True, True, False, False, True)
        log("set " + path + "=" + value + " -> " + str(ok))
    except Exception as exc:
        log("set " + path + " fail " + repr(exc)[:140])

setdef("LeftHandIK.ItemALength", "28.000000")
setdef("LeftHandIK.ItemBLength", "26.000000")
setdef("LeftHandIK.Weight", "1.000000")

# Keep weight public but default to 1 so a missing AnimBP pin still solves while a weapon is held.
# Character/ABP will later drive 0 when unarmed.
try:
    rig.remove_member_variable("LeftHandWeight")
    log("removed weight")
except Exception as exc:
    log("remove weight fail " + repr(exc)[:120])
try:
    added = rig.add_member_variable("LeftHandWeight", "float", True, False, "1.0")
    log("readd weight=" + str(added))
except Exception as exc:
    log("readd weight fail " + repr(exc)[:140])

# Recreate getter if needed
graph = ctrl.get_graph()
has_getter = False
for n in graph.get_nodes():
    if n.get_name() == "GetLeftHandWeight":
        has_getter = True
if not has_getter:
    try:
        vnode = ctrl.add_variable_node("LeftHandWeight", "float", None, True, "1.0", u.Vector2D(200.0, 640.0), "GetLeftHandWeight", True, False)
        log("getter=" + str(vnode))
        ctrl.add_link("GetLeftHandWeight.Value", "LeftHandIK.Weight", True, False)
    except Exception as exc:
        log("getter fail " + repr(exc)[:140])
else:
    try:
        ctrl.add_link("GetLeftHandWeight.Value", "LeftHandIK.Weight", True, False)
        log("relinked weight")
    except Exception as exc:
        log("relink weight fail " + repr(exc)[:80])

try:
    bel.compile_blueprint(rig)
    log("rig compiled")
except Exception as exc:
    log("rig compile fail " + repr(exc)[:140])
a.save_loaded_asset(rig, False)

# Reassign rig to force pin rebuild: FootIK then WeaponHold
abp = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")

def assign(path_c):
    text = "(BlueprintRigClass=\"/Script/ControlRig.ControlRigBlueprintGeneratedClass'" + path_c + "'\",ControlRigAsset=None)"
    ref.import_text(text)
    inner.set_editor_property("control_rig_asset_reference", ref)
    cr.set_editor_property("node", inner)
    bel.compile_blueprint(abp)
    log("assigned " + path_c + " pins=" + str(len(bel.list_all_pins(cr))))
    for p in bel.list_all_pins(cr):
        log("  pin " + str(p.get_pin_name()))

assign("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK.CR_Mannequin_FootIK_C")
# reload node after compile
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
inner = cr.get_editor_property("node")
ref = inner.get_editor_property("control_rig_asset_reference")
assign("/Game/Combat/Rigs/CR_WeaponHold.CR_WeaponHold_C")
a.save_loaded_asset(abp, False)
log("done")
