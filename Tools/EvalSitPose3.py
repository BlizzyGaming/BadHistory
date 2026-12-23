"""Search seated pose rotations that put the head down and feet forward."""
import unreal as u

idle = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
opts = u.AnimPoseEvaluationOptions()


def log(msg):
    u.log("SIT3 " + str(msg))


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
    return {
        "head": t("head"),
        "pelvis": t("pelvis"),
        "foot_l": t("foot_l"),
        "foot_r": t("foot_r"),
        "hand_l": t("hand_l"),
        "hand_r": t("hand_r"),
    }


def fmt(m):
    parts = []
    for key, v in m.items():
        parts.append(key + "=(" + str(round(v.x, 1)) + "," + str(round(v.y, 1)) + "," + str(round(v.z, 1)) + ")")
    return " ".join(parts)


# Coarse search
best = []
for thigh_yaw in [60, 75, 90]:
    for calf in [(-70, 0, 0), (0, -70, 0), (0, 70, 0), (0, 0, -70), (0, 0, 70), (-40, -40, 0), (40, 0, 0)]:
        pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
        pose = apply(pose, "thigh_l", 0.0, float(thigh_yaw), 8.0)
        pose = apply(pose, "thigh_r", 0.0, float(thigh_yaw), -8.0)
        pose = apply(pose, "calf_l", float(calf[0]), float(calf[1]), float(calf[2]))
        pose = apply(pose, "calf_r", float(calf[0]), float(calf[1]), float(-calf[2] if calf[2] else 0.0))
        pose = apply(pose, "spine_01", 8.0, 0.0, 0.0)
        pose = apply(pose, "spine_02", 6.0, 0.0, 0.0)
        pose = apply(pose, "upperarm_l", 10.0, 30.0, -30.0)
        pose = apply(pose, "upperarm_r", 10.0, -30.0, 30.0)
        pose = apply(pose, "lowerarm_l", 0.0, 25.0, -20.0)
        pose = apply(pose, "lowerarm_r", 0.0, -25.0, 20.0)
        pose = drop_pelvis(pose, -48.0)
        m = metrics(pose)
        score = m["head"].z + abs(m["foot_l"].z - 12.0) + abs(m["foot_r"].z - 12.0)
        # Prefer feet in front of pelvis along +Y (mannequin forward)
        if m["foot_l"].y < m["pelvis"].y:
            score += 40
        best.append((score, thigh_yaw, calf, m))

best.sort(key=lambda item: item[0])
for item in best[:8]:
    log("BEST score=" + str(round(item[0], 1)) + " yaw=" + str(item[1]) + " calf=" + str(item[2]) + " " + fmt(item[3]))

# Also try pelvis drop amounts on the current best rotation set
top = best[0]
for dz in [-36.0, -42.0, -48.0, -54.0, -60.0]:
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
    pose = apply(pose, "thigh_l", 0.0, float(top[1]), 8.0)
    pose = apply(pose, "thigh_r", 0.0, float(top[1]), -8.0)
    pose = apply(pose, "calf_l", float(top[2][0]), float(top[2][1]), float(top[2][2]))
    pose = apply(pose, "calf_r", float(top[2][0]), float(top[2][1]), float(-top[2][2] if top[2][2] else 0.0))
    pose = apply(pose, "spine_01", 8.0, 0.0, 0.0)
    pose = apply(pose, "spine_02", 6.0, 0.0, 0.0)
    pose = apply(pose, "upperarm_l", 10.0, 30.0, -30.0)
    pose = apply(pose, "upperarm_r", 10.0, -30.0, 30.0)
    pose = apply(pose, "lowerarm_l", 0.0, 25.0, -20.0)
    pose = apply(pose, "lowerarm_r", 0.0, -25.0, 20.0)
    pose = drop_pelvis(pose, dz)
    log("DROP " + str(dz) + " " + fmt(metrics(pose)))

log("done")
