"""Editor migration for CR_WeaponHold. Keep the animation's hand rotation and elbow plane."""
import unreal as u

assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
a = u.EditorAssetLibrary
rig = a.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
ctrl = rig.get_controller()
graph = ctrl.get_graph()

def unit(name, path, x, y):
    node = graph.find_node_by_name(name)
    if not node:
        node = ctrl.add_unit_node_from_struct_path(path, "Execute", [x, y], name, True, False)
    if not node:
        raise RuntimeError(name)
    return node

def link(src, dst):
    pin = graph.find_pin(dst)
    if not pin or not graph.find_pin(src):
        raise RuntimeError((src,dst))
    if src not in [p.get_pin_path() for p in pin.get_linked_source_pins()]:
        if not ctrl.add_link(src, dst, True, False):
            raise RuntimeError((src,dst))

ctrl.open_undo_bracket("Preserve authored wrist and elbow during weapon IK")
try:
    for i, (node,bone) in enumerate((("GripDriver","hand_r"),("AnimatedWrist","hand_l"),("AnimatedElbow","lowerarm_l"))):
        unit(node, "/Script/ControlRig.RigUnit_GetTransform", 270, 900 + 280*i)
        ctrl.set_pin_default_value(node+".Item", '(Type=Bone,Name="'+bone+'")', True, True, False, False, True)
        ctrl.set_pin_default_value(node+".Space","GlobalSpace",True,True,False,False,True)
        ctrl.set_pin_default_value(node+".bInitial","False",True,True,False,False,True)
        if bone not in graph.find_pin(node+".Item").get_default_value():
            raise RuntimeError("missing bone "+bone)
    unit("SupportPoint", "/Script/RigVM.RigVMFunction_MathTransformTransformVector", 680, 910)
    # LeftHandGoal carries a location relative to hand_r, not a world-space
    # wrist orientation. Reconstruct using the right hand from this evaluation.
    link("GripDriver.Transform","SupportPoint.Transform")
    link("GetLeftHandGoal3.Transform.Translation","SupportPoint.Location")
    eff = "LeftHandIKSimple.Effector"
    if graph.find_pin(eff).get_linked_source_pins():
        ctrl.break_link("GetLeftHandGoal3.Transform",eff,True,False)
    link("SupportPoint.Result",eff+".Translation")
    link("AnimatedWrist.Transform.Rotation",eff+".Rotation")
    # The authored left wrist lies on +Y in upperarm_l space, so the
    # elbow pole points along -Y. +Y rolls both arm segments by 180°.
    ctrl.set_pin_default_value("LeftHandIKSimple.SecondaryAxis","(X=0.000000,Y=-1.000000,Z=0.000000)",
                               True,True,False,False,True)
    assert "Y=-1." in graph.find_pin("LeftHandIKSimple.SecondaryAxis").get_default_value()
    link("AnimatedElbow.Transform.Translation","LeftHandIKSimple.PoleVector")
    link("GetLeftHandWeight.Value","LeftHandIKSimple.Weight")
    if not u.BlueprintEditorLibrary.compile_blueprint(rig):
        raise RuntimeError("Control Rig compile failed")
except Exception:
    ctrl.cancel_undo_bracket()
    raise
ctrl.close_undo_bracket()
assert a.save_loaded_asset(rig,False)
u.log("ARM7 wrist rig saved")
