"""Finish left-hand IK Rig bone and goal setup."""
import unreal as u

def log(msg):
    u.log("M7LH2 " + str(msg))

a = u.EditorAssetLibrary
rig = a.load_asset("/Game/Combat/Rigs/IK_WeaponHands")
ctrl = u.IKRigController.get_controller(rig)
log("solvers=" + str(ctrl.get_num_solvers()))
try:
    log("end now=" + str(ctrl.get_end_bone(0)))
except Exception as exc:
    log("end now fail " + repr(exc))
for bone in ["hand_l", "ik_hand_l", "lowerarm_l"]:
    try:
        ok = ctrl.set_end_bone(bone, 0)
        log("set end " + bone + "=" + str(ok) + " now=" + str(ctrl.get_end_bone(0)))
        if ok:
            break
    except Exception as exc:
        log("set end " + bone + " fail " + repr(exc))
try:
    goals = list(ctrl.get_all_goals())
    log("goals=" + str(goals))
except Exception as exc:
    log("goals fail " + repr(exc))
    goals = []
if not any("LeftHandGoal" in str(g) for g in goals):
    try:
        log("add goal=" + str(ctrl.add_new_goal("LeftHandGoal", "hand_l")))
    except Exception as exc:
        log("add goal fail " + repr(exc))
try:
    log("connect=" + str(ctrl.connect_goal_to_solver("LeftHandGoal", 0)))
except Exception as exc:
    log("connect fail " + repr(exc))
try:
    log("validate=" + str(ctrl.validate_ik_rig()))
except Exception as exc:
    log("validate fail " + repr(exc))
a.save_loaded_asset(rig, False)
cdo = u.get_default_object(u.IKRigComponent)
for name in ["set_ik_rig_goal", "set_ik_rig_goal_transform", "set_ik_rig_goal_position_and_rotation"]:
    fn = getattr(cdo, name, None)
    log(name + " doc=" + str(getattr(fn, "__doc__", None))[:700])
for prop in ["ik_rig_asset", "ik_rig", "skeletal_mesh_component"]:
    try:
        log("cdo." + prop + "=" + str(cdo.get_editor_property(prop)))
    except Exception as exc:
        log("cdo." + prop + " fail " + repr(exc))
log("done")
