"""Refresh open ABP editors and search for newly exposed Control Rig pins."""
import unreal as u

def log(msg):
    u.log("M7RE " + str(msg))

bel = u.BlueprintEditorLibrary
abp = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
try:
    bel.refresh_open_editors_for_blueprint(abp)
    log("refreshed editors")
except Exception as exc:
    log("refresh editors fail " + repr(exc)[:160])
try:
    bel.refresh_all_open_blueprint_editors()
    log("refreshed all")
except Exception as exc:
    log("refresh all fail " + repr(exc)[:160])

anim = [g for g in abp.get_animation_graphs() if g.get_name() == "AnimGraph"][0]
cr = anim.get_graph_nodes_of_class(u.AnimGraphNode_ControlRig)[0]
for name in ["LeftHandWeight", "LeftHandGoal", "ShouldDoIKTrace", "Alpha"]:
    try:
        pin = cr.find_input_pin(name)
        log("find " + name + "=" + str(pin) + " valid=" + str(pin.is_valid() if pin and hasattr(pin, "is_valid") else None))
        if pin:
            try:
                log("  name=" + str(pin.get_pin_name()) + " val=" + str(pin.get_pin_value())[:80])
            except Exception as exc:
                log("  dump fail " + repr(exc)[:80])
    except Exception as exc:
        log("find " + name + " fail " + repr(exc)[:120])

pins = bel.list_all_pins(cr)
log("pins=" + str(len(pins)))
for p in pins:
    log(" pin " + str(p.get_pin_name()))

# AnimBP generated class properties
try:
    gen = abp.generated_class()
    cdo = u.get_default_object(gen)
    log("abp cdo=" + str(cdo))
    for name in ["left_hand_weight", "LeftHandWeight", "should_do_ik_trace", "left_hand_goal"]:
        try:
            log("cdo " + name + "=" + str(cdo.get_editor_property(name)))
        except Exception as exc:
            log("cdo " + name + " fail " + repr(exc)[:80])
except Exception as exc:
    log("abp cdo fail " + repr(exc)[:120])
log("done")
