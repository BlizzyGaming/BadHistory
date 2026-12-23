"""Configure the debug hand_l offset so Control Rig evaluation can be verified."""
import unreal as u

def log(msg):
    u.log("M7DH " + str(msg))

rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
# Additive local +25 on Z for hand_l
value = '((Item=(Type=Bone,Name="hand_l"),Transform=(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=25.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))))'
try:
    ok = ctrl.set_pin_default_value("DebugHandL.ItemToModify", value, True, True, False, False, True)
    log("set item=" + str(ok))
except Exception as exc:
    log("set item fail " + repr(exc)[:180])
try:
    ok = ctrl.set_pin_default_value("DebugHandL.Mode", "AdditiveGlobal", True, True, False, False, True)
    log("set mode=" + str(ok))
except Exception as exc:
    log("set mode fail " + repr(exc)[:120])
u.BlueprintEditorLibrary.compile_blueprint(rig)
u.EditorAssetLibrary.save_loaded_asset(rig, False)
graph = ctrl.get_graph()
for n in graph.get_nodes():
    if n.get_name() == "DebugHandL":
        for p in n.get_pins():
            log(p.get_name() + "=" + str(p.get_default_value())[:120])
log("done")
