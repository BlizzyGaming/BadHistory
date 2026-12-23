"""Retest AnimPose set_bone_pose return values and seated candidates."""
import unreal as u

idle = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
opts = u.AnimPoseEvaluationOptions()


def log(msg):
    u.log("SIT2 " + str(msg))


log("SPACES " + str([n for n in dir(u.AnimPoseSpaces) if n[0] != "_"]))
pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
thigh = u.AnimPoseExtensions.get_bone_pose(pose, "thigh_l", u.AnimPoseSpaces.LOCAL)
log("THIGH local rot=" + str(thigh.rotation) + " trans=" + str(thigh.translation))

extra = u.Rotator(80.0, 0.0, 0.0).quaternion()
new_rot = thigh.rotation * extra
log("NEWROT " + str(new_rot))
new_xf = u.Transform(thigh.translation, new_rot.rotator(), thigh.scale3d)
log("NEWXF " + str(new_xf))

returned = u.AnimPoseExtensions.set_bone_pose(pose, new_xf, "thigh_l", u.AnimPoseSpaces.LOCAL)
log("RETURN type=" + str(type(returned)) + " val=" + str(returned))
after_orig = u.AnimPoseExtensions.get_bone_pose(pose, "thigh_l", u.AnimPoseSpaces.LOCAL)
log("AFTER orig thigh=" + str(after_orig.rotation))
if returned:
    after_ret = u.AnimPoseExtensions.get_bone_pose(returned, "thigh_l", u.AnimPoseSpaces.LOCAL)
    log("AFTER ret thigh=" + str(after_ret.rotation))
    foot = u.AnimPoseExtensions.get_bone_pose(returned, "foot_l", u.AnimPoseSpaces.WORLD)
    log("AFTER ret foot_l=" + str(foot.translation))
    head = u.AnimPoseExtensions.get_bone_pose(returned, "head", u.AnimPoseSpaces.WORLD)
    log("AFTER ret head=" + str(head.translation))

# Try assigning pose = set_bone_pose for a full sit
pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)


def apply(pose, bone, pitch, yaw, roll, space):
    xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, space)
    extra = u.Rotator(pitch, yaw, roll).quaternion()
    new_rot = xf.rotation * extra
    new_xf = u.Transform(xf.translation, new_rot.rotator(), xf.scale3d)
    result = u.AnimPoseExtensions.set_bone_pose(pose, new_xf, bone, space)
    return result if result else pose


for bone, pyr in [
    ("thigh_l", (75.0, 0.0, 8.0)),
    ("thigh_r", (75.0, 0.0, -8.0)),
    ("calf_l", (-80.0, 0.0, 0.0)),
    ("calf_r", (-80.0, 0.0, 0.0)),
    ("spine_01", (10.0, 0.0, 0.0)),
    ("upperarm_l", (15.0, 25.0, -25.0)),
    ("upperarm_r", (15.0, -25.0, 25.0)),
    ("lowerarm_l", (0.0, 0.0, -35.0)),
    ("lowerarm_r", (0.0, 0.0, 35.0)),
]:
    pose = apply(pose, bone, pyr[0], pyr[1], pyr[2], u.AnimPoseSpaces.LOCAL)

parts = []
for bone in ["pelvis", "head", "foot_l", "foot_r", "hand_l", "hand_r"]:
    t = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD).translation
    parts.append(bone + "=(" + str(round(t.x, 1)) + "," + str(round(t.y, 1)) + "," + str(round(t.z, 1)) + ")")
log("SITLOCAL " + " ".join(parts))

# Try other axes
for axis_name, pyr_l, pyr_r, calf_l, calf_r in [
    ("yaw", (0, 80, 0), (0, 80, 0), (0, -80, 0), (0, -80, 0)),
    ("roll", (0, 0, 80), (0, 0, -80), (0, 0, -80), (0, 0, 80)),
    ("negpitch", (-80, 0, 0), (-80, 0, 0), (80, 0, 0), (80, 0, 0)),
]:
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
    pose = apply(pose, "thigh_l", pyr_l[0], pyr_l[1], pyr_l[2], u.AnimPoseSpaces.LOCAL)
    pose = apply(pose, "thigh_r", pyr_r[0], pyr_r[1], pyr_r[2], u.AnimPoseSpaces.LOCAL)
    pose = apply(pose, "calf_l", calf_l[0], calf_l[1], calf_l[2], u.AnimPoseSpaces.LOCAL)
    pose = apply(pose, "calf_r", calf_r[0], calf_r[1], calf_r[2], u.AnimPoseSpaces.LOCAL)
    parts = []
    for bone in ["head", "foot_l", "foot_r", "calf_l"]:
        t = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD).translation
        parts.append(bone + "=(" + str(round(t.x, 1)) + "," + str(round(t.y, 1)) + "," + str(round(t.z, 1)) + ")")
    log(axis_name + " " + " ".join(parts))

log("done")
