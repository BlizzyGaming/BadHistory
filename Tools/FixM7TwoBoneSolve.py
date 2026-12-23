"""Replace the non-solving PerItem IK with TwoBoneIKSimple and disable the debug hand offset."""
import unreal as u

def log(msg):
    u.log("M7FX " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()

# Dump PBIK effectors for a possible fallback.
for n in graph.get_nodes():
    if n.get_name() == "PBIK":
        for p in n.get_pins():
            if p.get_name() in ("Effectors", "Root"):
                log("PBIK." + p.get_name() + "=" + str(p.get_default_value())[:400])

# Disable debug offset
try:
    ctrl.set_pin_default_value("DebugHandL.Weight", "0.000000", True, True, False, False, True)
    log("debug weight 0")
except Exception as exc:
    log("debug weight fail " + repr(exc)[:80])

# Add classic TwoBoneIKSimple
node = None
for method in ["Execute", "ExecutePin"]:
    try:
        node = ctrl.add_unit_node_from_struct_path("/Script/ControlRig.RigUnit_TwoBoneIKSimple", method, [620.0, 560.0], "LeftHandIKSimple", True, False)
        log("simple method " + method + "=" + str(node))
        if node:
            break
    except Exception as exc:
        log("simple method " + method + " fail " + repr(exc)[:140])

if node:
    for p in node.get_pins():
        log(" simple pin " + p.get_name() + " cpp=" + str(p.get_cpp_type()) + " def=" + str(p.get_default_value())[:70])

def setdef(path, value):
    try:
        ok = ctrl.set_pin_default_value(path, value, True, True, False, False, True)
        log("set " + path + "=" + value + " -> " + str(ok))
    except Exception as exc:
        log("set " + path + " fail " + repr(exc)[:140])

if node:
    setdef("LeftHandIKSimple.BoneA", "upperarm_l")
    setdef("LeftHandIKSimple.BoneB", "lowerarm_l")
    setdef("LeftHandIKSimple.EffectorBone", "hand_l")
    setdef("LeftHandIKSimple.PrimaryAxis", "(X=1.000000,Y=0.000000,Z=0.000000)")
    setdef("LeftHandIKSimple.SecondaryAxis", "(X=0.000000,Y=1.000000,Z=0.000000)")
    setdef("LeftHandIKSimple.PoleVector", "(X=-20.000000,Y=40.000000,Z=120.000000)")
    setdef("LeftHandIKSimple.PoleVectorKind", "Location")
    setdef("LeftHandIKSimple.bEnableStretch", "False")
    setdef("LeftHandIKSimple.Weight", "1.000000")
    setdef("LeftHandIKSimple.BoneALength", "0.000000")
    setdef("LeftHandIKSimple.BoneBLength", "0.000000")
    # Rewire execute: PBIK -> Simple -> Debug
    try:
        ctrl.break_link("PBIK.ExecutePin", "LeftHandIK.ExecutePin", True, False)
    except Exception as exc:
        log("break pbik fail " + repr(exc)[:80])
    try:
        ctrl.break_link("LeftHandIK.ExecutePin", "DebugHandL.ExecutePin", True, False)
    except Exception as exc:
        log("break debug fail " + repr(exc)[:80])
    try:
        log("link pbik simple=" + str(ctrl.add_link("PBIK.ExecutePin", "LeftHandIKSimple.ExecutePin", True, False)))
    except Exception as exc:
        log("link pbik simple fail " + repr(exc)[:120])
        try:
            log("link pbik simple2=" + str(ctrl.add_link("PBIK.ExecutePin", "LeftHandIKSimple.Execute", True, False)))
        except Exception as exc2:
            log("link pbik simple2 fail " + repr(exc2)[:120])
    try:
        log("link goal=" + str(ctrl.add_link("GetLeftHandGoal3.Transform", "LeftHandIKSimple.Effector", True, False)))
    except Exception as exc:
        log("link goal fail " + repr(exc)[:120])
    try:
        log("link weight=" + str(ctrl.add_link("GetLeftHandWeight.Value", "LeftHandIKSimple.Weight", True, False)))
    except Exception as exc:
        log("link weight fail " + repr(exc)[:120])
    try:
        log("link debug=" + str(ctrl.add_link("LeftHandIKSimple.ExecutePin", "DebugHandL.ExecutePin", True, False)))
    except Exception as exc:
        log("link debug fail " + repr(exc)[:120])

u.BlueprintEditorLibrary.compile_blueprint(rig)
u.EditorAssetLibrary.save_loaded_asset(rig, False)
log("done")
