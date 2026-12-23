"""Create a left-hand IK Rig for weapon holding."""
import unreal as u

def log(msg):
    u.log("M7LH " + str(msg))

a = u.EditorAssetLibrary
if not a.does_directory_exist("/Game/Combat/Rigs"):
    a.make_directory("/Game/Combat/Rigs")

path = "/Game/Combat/Rigs/IK_WeaponHands"
rig = a.load_asset(path)
if not rig:
    factory = u.IKRigDefinitionFactory()
    rig = factory.create_new_ik_rig_asset("/Game/Combat/Rigs", "IK_WeaponHands")
    log("created=" + str(rig))
else:
    log("existing=" + str(rig))

mesh = a.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
ctrl = u.IKRigController.get_controller(rig)
log("set mesh=" + str(ctrl.set_skeletal_mesh(mesh)))

# Rebuild solvers if needed
try:
    nsol = ctrl.get_num_solvers()
    log("solvers=" + str(nsol))
except Exception as exc:
    nsol = 0
    log("solvers fail " + repr(exc))

solver_index = 0
if nsol < 1:
    added = False
    for candidate in [
        "IKRigLimbSolver",
        "/Script/IKRig.IKRigLimbSolver",
        "FIKRigLimbSolver",
        "Limb Solver",
        "IKRigFBIKSolver",
        "/Script/IKRig.IKRigFBIKSolver",
        "IKRigBodyMoverSolver",
    ]:
        try:
            solver_index = ctrl.add_solver(candidate)
            log("add solver " + str(candidate) + " -> " + str(solver_index))
            added = True
            break
        except Exception as exc:
            log("add solver fail " + str(candidate) + " " + repr(exc))
    if not added:
        raise RuntimeError("could not add limb solver")
else:
    solver_index = 0

log("start=" + str(ctrl.set_start_bone("upperarm_l", solver_index)))
log("end=" + str(ctrl.set_end_bone("hand_l", solver_index)))

goals = []
try:
    goals = list(ctrl.get_all_goals())
except Exception as exc:
    log("goals fail " + repr(exc))
log("goals=" + str(goals))
has_goal = False
for g in goals:
    if "LeftHandGoal" in str(g):
        has_goal = True
if not has_goal:
    try:
        log("add goal=" + str(ctrl.add_new_goal("LeftHandGoal", "hand_l")))
    except Exception as exc:
        log("add goal fail " + repr(exc))
log("connect=" + str(ctrl.connect_goal_to_solver("LeftHandGoal", solver_index)))
try:
    log("validate=" + str(ctrl.validate_ik_rig()))
except Exception as exc:
    log("validate fail " + repr(exc))

a.save_loaded_asset(rig, False)
log("saved " + path)

cdo = u.get_default_object(u.IKRigComponent)
for name in ["set_ik_rig_goal", "set_ik_rig_goal_transform", "set_ik_rig_goal_position_and_rotation", "add_ik_goals"]:
    fn = getattr(cdo, name, None)
    log(name + " doc=" + str(getattr(fn, "__doc__", None))[:600])
for prop in ["ik_rig_asset", "ik_rig", "skeletal_mesh", "IKRigAsset"]:
    try:
        log("cdo." + prop + "=" + str(cdo.get_editor_property(prop)))
    except Exception as exc:
        log("cdo." + prop + " fail " + repr(exc))
log("done")
