"""Probe animation authoring APIs, vehicle bounds, and AnimBP write support."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("PROBE " + str(msg)[:900])


# Vehicle component bounds
for path in [
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Vehicles/BP_Silverline",
]:
    cdo = u.get_default_object(a.load_blueprint_class(path))
    mesh = cdo.get_editor_property("mesh")
    try:
        origin, extent, radius = mesh.get_local_bounds()
        log(path.split("/")[-1] + " local origin=" + str(origin) + " extent=" + str(extent) + " r=" + str(radius))
    except Exception as exc:
        log(path.split("/")[-1] + " local FAIL " + repr(exc))
    try:
        log(path.split("/")[-1] + " rel loc=" + str(mesh.get_editor_property("relative_location")))
        log(path.split("/")[-1] + " rel rot=" + str(mesh.get_editor_property("relative_rotation")))
    except Exception as exc:
        log("rel FAIL " + repr(exc))
    try:
        box = mesh.get_editor_property("bounds")
        log(path.split("/")[-1] + " bounds=" + str(box))
    except Exception as exc:
        log("bounds FAIL " + repr(exc))

# AnimBP write support
try:
    dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "EventGraph", False)).get_editor_property("dsl")
    log("ABP EventGraph len=" + str(len(dsl or "")))
except Exception as exc:
    log("ABP EventGraph FAIL " + repr(exc))

# Duplicate support
log("dup exists helper " + str(hasattr(a, "duplicate_asset")))

# Animation APIs
for obj_name in ["AnimPoseExtensions", "AnimationLibrary", "AnimSequence", "AnimBlueprintFactory", "AnimSequenceFactory", "PoseAssetFactory"]:
    obj = getattr(u, obj_name, None)
    log("HAS " + obj_name + "=" + str(obj is not None))
    if obj is None:
        continue
    names = [n for n in dir(obj) if not n.startswith("_")]
    log(obj_name + " methods " + ",".join(names[:80]))

idle = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
log("IDLE " + str(idle) + " class=" + str(idle.get_class().get_name()))
for prop in ["skeleton", "sequence_length", "rate_scale"]:
    try:
        log("IDLE " + prop + "=" + str(idle.get_editor_property(prop)))
    except Exception as exc:
        log("IDLE " + prop + " FAIL " + repr(exc))
try:
    log("IDLE controller=" + str(idle.get_editor_property("controller")))
except Exception as exc:
    log("IDLE controller FAIL " + repr(exc))
try:
    log("IDLE data_model=" + str(idle.get_editor_property("data_model")))
except Exception as exc:
    log("IDLE data_model FAIL " + repr(exc))
log("IDLE dir sample " + ",".join([n for n in dir(idle) if "bone" in n.lower() or "pose" in n.lower() or "control" in n.lower() or "track" in n.lower()][:60]))

# Sample idle pose bones
try:
    opts = u.AnimPoseEvaluationOptions()
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
    log("POSE " + str(pose))
    names = list(u.AnimPoseExtensions.get_bone_names(pose))
    log("BONES " + str(len(names)) + " " + ",".join([str(n) for n in names[:40]]))
    for bone in ["pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r", "spine_01", "upperarm_l", "lowerarm_l", "hand_l"]:
        try:
            xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
            log("BONE " + bone + " " + str(xf))
        except Exception as exc:
            log("BONE " + bone + " FAIL " + repr(exc))
except Exception as exc:
    log("POSE FAIL " + repr(exc))

# Blend space samples
bs = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run")
log("BS dir " + ",".join([n for n in dir(bs) if "sample" in n.lower() or "axis" in n.lower()][:40]))
try:
    log("BS samples=" + str(bs.get_editor_property("sample_data")))
except Exception as exc:
    log("BS samples FAIL " + repr(exc))

log("done")
