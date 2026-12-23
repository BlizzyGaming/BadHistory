"""Evaluate seated mannequin pose candidates against the idle pose. Does not save assets."""
import unreal as u

a = u.EditorAssetLibrary
idle = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
opts = u.AnimPoseEvaluationOptions()


def log(msg):
    u.log("SITPOSE " + str(msg))


def qmul(a, b):
    return u.Quat(
        a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
        a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
        a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w,
        a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z,
    )


def apply_local(pose, bone, pitch, yaw, roll):
    xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
    extra = u.Rotator(pitch, yaw, roll).quaternion()
    new_rot = qmul(xf.rotation, extra)
    new_xf = u.Transform(xf.translation, new_rot.rotator(), xf.scale3d)
    u.AnimPoseExtensions.set_bone_pose(pose, new_xf, bone, u.AnimPoseSpaces.LOCAL)
    return pose


def summarize(label, pose):
    parts = []
    for bone in ["pelvis", "head", "foot_l", "foot_r", "hand_l", "hand_r", "calf_l"]:
        xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD)
        t = xf.translation
        parts.append(bone + "=(" + str(round(t.x, 1)) + "," + str(round(t.y, 1)) + "," + str(round(t.z, 1)) + ")")
    log(label + " " + " ".join(parts))


base = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
summarize("IDLE", base)

candidates = {
    "A_pitch80": {
        "thigh_l": (80, 0, 0),
        "thigh_r": (80, 0, 0),
        "calf_l": (-85, 0, 0),
        "calf_r": (-85, 0, 0),
        "spine_01": (8, 0, 0),
        "upperarm_l": (0, 35, -20),
        "upperarm_r": (0, -35, 20),
        "lowerarm_l": (0, 0, -40),
        "lowerarm_r": (0, 0, 40),
    },
    "B_yaw80": {
        "thigh_l": (0, 80, 0),
        "thigh_r": (0, 80, 0),
        "calf_l": (0, -85, 0),
        "calf_r": (0, -85, 0),
        "spine_01": (0, 8, 0),
    },
    "C_roll80": {
        "thigh_l": (0, 0, 80),
        "thigh_r": (0, 0, -80),
        "calf_l": (0, 0, -85),
        "calf_r": (0, 0, 85),
        "spine_01": (8, 0, 0),
    },
    "D_pitch_neg": {
        "thigh_l": (-80, 0, 0),
        "thigh_r": (-80, 0, 0),
        "calf_l": (85, 0, 0),
        "calf_r": (85, 0, 0),
        "spine_01": (-8, 0, 0),
    },
    "E_thigh_yaw_calf_pitch": {
        "thigh_l": (0, 75, 10),
        "thigh_r": (0, 75, -10),
        "calf_l": (-80, 0, 0),
        "calf_r": (-80, 0, 0),
        "spine_02": (10, 0, 0),
        "upperarm_l": (20, 40, 0),
        "upperarm_r": (20, -40, 0),
        "lowerarm_l": (0, 30, 0),
        "lowerarm_r": (0, -30, 0),
    },
    "F_component_pitch": None,
}

for name, bones in candidates.items():
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
    if bones is None:
        # Apply component-space pitch to thighs/calves
        for bone, pitch in [("thigh_l", 80), ("thigh_r", 80), ("calf_l", -70), ("calf_r", -70)]:
            xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD)
            extra = u.Rotator(pitch, 0, 0).quaternion()
            new_rot = qmul(extra, xf.rotation)
            new_xf = u.Transform(xf.translation, new_rot.rotator(), xf.scale3d)
            u.AnimPoseExtensions.set_bone_pose(pose, new_xf, bone, u.AnimPoseSpaces.WORLD)
    else:
        for bone, pyr in bones.items():
            apply_local(pose, bone, pyr[0], pyr[1], pyr[2])
    summarize(name, pose)

# Also try pelvis drop with candidate A
pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
for bone, pyr in candidates["A_pitch80"].items():
    apply_local(pose, bone, pyr[0], pyr[1], pyr[2])
pelvis = u.AnimPoseExtensions.get_bone_pose(pose, "pelvis", u.AnimPoseSpaces.LOCAL)
dropped = u.Transform(u.Vector(pelvis.translation.x, pelvis.translation.y, pelvis.translation.z - 42.0), pelvis.rotation.rotator(), pelvis.scale3d)
u.AnimPoseExtensions.set_bone_pose(pose, dropped, "pelvis", u.AnimPoseSpaces.LOCAL)
summarize("A_pelvisdrop", pose)

log("done")
