"""Refine calf bends so both seated feet drop while staying forward."""
import unreal as u

idle = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
opts = u.AnimPoseEvaluationOptions()


def log(msg):
    u.log("SIT5 " + str(msg))


def apply(pose, bone, pitch, yaw, roll):
    xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
    extra = u.Rotator(float(pitch), float(yaw), float(roll)).quaternion()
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
    return {k: t(k) for k in ["head", "pelvis", "foot_l", "foot_r", "hand_l", "hand_r"]}


def fmt(m):
    parts = []
    for key, v in m.items():
        parts.append(key + "=(" + str(round(v.x, 1)) + "," + str(round(v.y, 1)) + "," + str(round(v.z, 1)) + ")")
    return " ".join(parts)


best = []
for thigh_roll in [-70, -80, -90]:
    for calf_l in [(p, y, r) for p in (-40, 0, 40) for y in (-80, -50, -20, 20, 50) for r in (-40, 0, 40)]:
        for calf_r_yaw in [-80, -50, -20, 20, 50, 80]:
            pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
            pose = apply(pose, "thigh_l", 0, 0, thigh_roll)
            pose = apply(pose, "thigh_r", 0, 0, thigh_roll)
            pose = apply(pose, "calf_l", *calf_l)
            pose = apply(pose, "calf_r", calf_l[0], calf_r_yaw, -calf_l[2])
            pose = drop_pelvis(pose, -50.0)
            m = metrics(pose)
            score = abs(m["foot_l"].z - 16.0) + abs(m["foot_r"].z - 16.0)
            score += abs(m["foot_l"].y - 55.0) * 0.3 + abs(m["foot_r"].y - 55.0) * 0.3
            score += abs(m["foot_l"].x - 12.0) * 0.4 + abs(m["foot_r"].x + 12.0) * 0.4
            if m["foot_l"].y < 25 or m["foot_r"].y < 25:
                score += 50
            best.append((score, thigh_roll, calf_l, calf_r_yaw, m))

best.sort(key=lambda item: item[0])
for item in best[:12]:
    log(
        "BEST score="
        + str(round(item[0], 1))
        + " roll="
        + str(item[1])
        + " calfL="
        + str(item[2])
        + " calfRyaw="
        + str(item[3])
        + " "
        + fmt(item[4])
    )

top = best[0]
pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
pose = apply(pose, "thigh_l", 0, 0, top[1])
pose = apply(pose, "thigh_r", 0, 0, top[1])
pose = apply(pose, "calf_l", *top[2])
pose = apply(pose, "calf_r", top[2][0], top[3], -top[2][2])
pose = apply(pose, "spine_01", 12, 0, 0)
pose = apply(pose, "spine_02", 8, 0, 0)
pose = apply(pose, "upperarm_l", 25, 35, -25)
pose = apply(pose, "upperarm_r", 25, -35, 25)
pose = apply(pose, "lowerarm_l", 0, 40, -10)
pose = apply(pose, "lowerarm_r", 0, -40, 10)
pose = drop_pelvis(pose, -50.0)
log("FINAL " + fmt(metrics(pose)))
log("done")
