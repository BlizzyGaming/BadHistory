"""Inspect FootIK Control Rig editing APIs and ControlRigComponent runtime options."""
import unreal as u

def log(msg):
    u.log("M7FI " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK")
log("rig=" + str(rig))
try:
    ctrl = rig.get_controller()
    log("ctrl=" + str(ctrl) + " class=" + str(ctrl.get_class().get_name() if ctrl else None))
    log("ctrl dir=" + ",".join([n for n in dir(ctrl) if not n.startswith("_")][:80]))
except Exception as exc:
    log("ctrl fail " + repr(exc))
try:
    vm = rig.get_controller_by_name("")
    log("ctrl by name=" + str(vm))
except Exception as exc:
    log("ctrl by name fail " + repr(exc)[:140])

crc = u.get_default_object(u.ControlRigComponent)
for prop in [
    "update_rig_on_tick", "b_update_rig_on_tick", "enable_lazy_evaluation",
    "control_rig_mode", "rig_mode", "b_reset_transform_before_tick",
    "b_reset_initials_before_setup", "mapping_method",
]:
    try:
        log("crc." + prop + "=" + str(crc.get_editor_property(prop)))
    except Exception as exc:
        log("crc." + prop + " fail")

# Try assigning body rig on CDO
try:
    body = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Rigs/CR_Mannequin_Body")
    crc.set_control_rig_class(body.generated_class())
    log("set body class ok")
except Exception as exc:
    log("set body class fail " + repr(exc)[:180])
log("done")
