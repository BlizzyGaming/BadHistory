"""Search mirrored seated leg rotations so both feet go forward."""
import unreal as u

idle = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
opts = u.AnimPoseEvaluationOptions()


def log(msg):
    u.log("SIT4 " + str(msg))


def apply(pose, bone, pitch, yaw, roll):
    xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
    extra = u.Rotator(pitch, yaw, roll).quaternion()
    new_rot = xf.rotation * extra
    new_xf = u.Transform(xf.translation, new_rot.rotator(), xf.scale3d)
    result = u.AnimPoseExtensions.set_bone_pose(pose, new_xf, bone, u.AnimPoseSpaces.LOCAL)
    return result if result else pose


def drop_pelvis(pose, dz):
    xf = u.AnimPoseExtensions.get_bone_pose(pose, "pelvis", u.AnimPoseSpaces.LOCAL)
    new_xf = u.Transform(
        u.Vector(xf.translation.x, xf.translation.y, xf.translation.z + dz),
        xf.rotation.rotator(),
        xf.scale3d,
    )
    result = u.AnimPoseExtensions.set_bone_pose(pose, new_xf, "pelvis", u.AnimPoseSpaces.LOCAL)
    return result if result else pose


def metrics(pose):
    def t(bone):
        return u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD).translation
    return {k: t(k) for k in ["head", "pelvis", "foot_l", "foot_r", "hand_l", "hand_r", "calf_l", "calf_r"]}


def fmt(m):
    parts = []
    for key, v in m.items():
        parts.append(key + "=(" + str(round(v.x, 1)) + "," + str(round(v.y, 1)) + "," + str(round(v.z, 1)) + ")")
    return " ".join(parts)


best = []
thigh_opts = [
    ((0, 80, 0), (0, -80, 0)),
    ((0, -80, 0), (0, 80, 0)),
    ((80, 0, 0), (-80, 0, 0)),
    ((-80, 0, 0), (80, 0, 0)),
    ((0, 0, 80), (0, 0, 80)),
    ((0, 0, -80), (0, 0, -80)),
    ((0, 0, 80), (0, 0, -80)),
    ((70, 20, 0), (-70, 20, 0)),
    ((0, 70, 20), (0, -70, -20)),
]
calf_opts = [
    ((0, -70, 0), (0, 70, 0)),
    ((0, 70, 0), (0, -70, 0)),
    ((-70, 0, 0), (-70, 0, 0)),
    ((70, 0, 0), (70, 0, 0)),
    ((0, 0, -70), (0, 0, 70)),
    ((0, 0, 70), (0, 0, -70)),
    ((-50, -40, 0), (-50, 40, 0)),
    ((0, -50, 0), (0, -50, 0)),
]

for thighs in thigh_opts:
    for calves in calf_opts:
        pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
        pose = apply(pose, "thigh_l", *thighs[0])
        pose = apply(pose, "thigh_r", *thighs[1])
        pose = apply(pose, "calf_l", *calves[0])
        pose = apply(pose, "calf_r", *calves[1])
        pose = drop_pelvis(pose, -46.0)
        m = metrics(pose)
        # Both feet forward of pelvis in +Y, similar height, not split wildly in X
        score = 0.0
        score += abs(m["foot_l"].z - 14.0) + abs(m["foot_r"].z - 14.0)
        score += abs(m["foot_l"].x - 12.0) + abs(m["foot_r"].x + 12.0)
        score += max(0.0, 20.0 - (m["foot_l"].y - m["pelvis"].y))
        score += max(0.0, 20.0 - (m["foot_r"].y - m["pelvis"].y))
        score += abs(m["foot_l"].y - m["foot_r"].y)
        best.append((score, thighs, calves, m))

best.sort(key=lambda item: item[0])
for item in best[:10]:
    log("BEST score=" + str(round(item[0], 1)) + " thigh=" + str(item[1]) + " calf=" + str(item[2]) + " " + fmt(item[3]))

# Arm candidates on the best legs
top = best[0]
arm_opts = [
    ((20, 40, -40), (20, -40, 40), (0, 30, -20), (0, -30, 20)),
    ((40, 20, -20), (40, -20, 20), (0, 40, 0), (0, -40, 0)),
    ((10, 50, -10), (10, -50, 10), (20, 20, 0), (20, -20, 0)),
    ((0, 60, -30), (0, -60, 30), (0, 35, -15), (0, -35, 15)),
    ((30, 0, -50), (30, 0, 50), (0, 0, -40), (0, 0, 40)),
]
for arms in arm_opts:
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
    pose = apply(pose, "thigh_l", *top[1][0])
    pose = apply(pose, "thigh_r", *top[1][1])
    pose = apply(pose, "calf_l", *top[2][0])
    pose = apply(pose, "calf_r", *top[2][1])
    pose = apply(pose, "spine_01", 10.0, 0.0, 0.0)
    pose = apply(pose, "spine_02", 8.0, 0.0, 0.0)
    pose = apply(pose, "upperarm_l", *arms[0])
    pose = apply(pose, "upperarm_r", *arms[1])
    pose = apply(pose, "lowerarm_l", *arms[2])
    pose = apply(pose, "lowerarm_r", *arms[3])
    pose = drop_pelvis(pose, -46.0)
    log("ARMS " + str(arms) + " " + fmt(metrics(pose)))

log("done")
