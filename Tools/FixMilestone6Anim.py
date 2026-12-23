"""Seat civilian drivers and restore pedestrian locomotion animation."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M6FIX " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_m6fix.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    return canonical


def apply_pose(pose, bone, pitch, yaw, roll):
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


def ensure_folder(path):
    if not a.does_directory_exist(path):
        a.make_directory(path)


# --- seated driver pose from the existing idle clip ---
ensure_folder("/Game/Traffic")
sit_path = "/Game/Traffic/MM_DriverSit"
if a.does_asset_exist(sit_path):
    a.delete_asset(sit_path)
if not a.duplicate_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle", sit_path):
    raise RuntimeError("could not duplicate idle into MM_DriverSit")
sit = a.load_asset(sit_path)
idle = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
opts = u.AnimPoseEvaluationOptions()
pose = u.AnimPoseExtensions.get_anim_pose_at_time(idle, 0.0, opts)
pose = apply_pose(pose, "thigh_l", 0, 0, -70)
pose = apply_pose(pose, "thigh_r", 0, 0, -70)
pose = apply_pose(pose, "calf_l", 0, -20, 0)
pose = apply_pose(pose, "calf_r", 0, -80, 0)
pose = apply_pose(pose, "spine_01", 12, 0, 0)
pose = apply_pose(pose, "spine_02", 8, 0, 0)
pose = apply_pose(pose, "upperarm_l", 25, 35, -25)
pose = apply_pose(pose, "upperarm_r", 25, -35, 25)
pose = apply_pose(pose, "lowerarm_l", 0, 40, -10)
pose = apply_pose(pose, "lowerarm_r", 0, -40, 10)
pose = drop_pelvis(pose, -50.0)
head = u.AnimPoseExtensions.get_bone_pose(pose, "head", u.AnimPoseSpaces.WORLD).translation
foot_l = u.AnimPoseExtensions.get_bone_pose(pose, "foot_l", u.AnimPoseSpaces.WORLD).translation
foot_r = u.AnimPoseExtensions.get_bone_pose(pose, "foot_r", u.AnimPoseSpaces.WORLD).translation
log("SIT head=" + str(head) + " foot_l=" + str(foot_l) + " foot_r=" + str(foot_r))

ctrl = sit.controller
ctrl.open_bracket("Bake driver sit pose", True)
try:
    ctrl.set_frame_rate(u.FrameRate(30, 1))
except Exception as exc:
    log("frame rate skip " + repr(exc))
try:
    ctrl.resize_number_of_frames(2)
except Exception as exc:
    log("resize frames skip " + repr(exc))
    try:
        ctrl.set_number_of_frames(u.FrameNumber(2))
    except Exception as exc2:
        log("set frames skip " + repr(exc2))

bone_names = [str(name) for name in u.AnimPoseExtensions.get_bone_names(pose)]
wrote = 0
for bone in bone_names:
    xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
    name = u.Name(bone)
    try:
        ctrl.add_bone_curve(name)
    except Exception:
        pass
    ok = ctrl.set_bone_track_keys(
        name,
        [xf.translation, xf.translation],
        [xf.rotation, xf.rotation],
        [xf.scale3d, xf.scale3d],
    )
    if ok:
        wrote += 1
ctrl.close_bracket(True)
a.save_loaded_asset(sit, False)
log("baked MM_DriverSit bones=" + str(wrote) + "/" + str(len(bone_names)))

# Confirm baked pose
baked = u.AnimPoseExtensions.get_anim_pose_at_time(sit, 0.0, opts)
baked_head = u.AnimPoseExtensions.get_bone_pose(baked, "head", u.AnimPoseSpaces.WORLD).translation
log("BAKED head=" + str(baked_head))

# --- NPC locomotion AnimBP: reuse Unarmed graph, drive ShouldMove from speed ---
abp_path = "/Game/Pedestrians/ABP_NPCLocomotion"
if not a.does_asset_exist(abp_path):
    if not a.duplicate_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", abp_path):
        raise RuntimeError("could not duplicate ABP_Unarmed")
    log("duplicated ABP_NPCLocomotion")
abp_dsl = read(abp_path)
old_move = "(set `self.ShouldMove` (and (> (`self.GroundSpeed`) 0.01) (!= (`CharacterMovementComponent.GetCurrentAcceleration` (`self.MovementComponent`)) _)))"
new_move = "(set `self.ShouldMove` (> (`self.GroundSpeed`) 8.0))"
if old_move not in abp_dsl and new_move not in abp_dsl:
    raise RuntimeError("ABP ShouldMove pattern not found:\n" + abp_dsl)
if old_move in abp_dsl:
    abp_dsl = abp_dsl.replace(old_move, new_move)
write(abp_path, abp_dsl)

# --- pedestrian defaults and BeginPlay anim restore ---
ped_path = "/Game/Pedestrians/BP_Pedestrian"
ped_bp = a.load_asset(ped_path)
ped_cdo = u.get_default_object(a.load_blueprint_class(ped_path))
ped_cdo.modify()
mesh = ped_cdo.get_editor_property("mesh")
mesh.set_editor_property("anim_class", a.load_blueprint_class(abp_path))
mesh.set_editor_property("animation_mode", u.AnimationMode.ANIMATION_BLUEPRINT)
mesh.set_editor_property(
    "visibility_based_anim_tick_option",
    u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES,
)
try:
    mesh.set_editor_property("enable_update_rate_optimizations", False)
except Exception as exc:
    log("URO skip " + repr(exc))
a.save_loaded_asset(ped_bp, False)

ped_dsl = read(ped_path)
old_swap = '''  (if (`KismetMathLibrary.RandomBool`)
    (`SkeletalMeshComponent.SetSkeletalMeshAsset` (`self.Mesh`) "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple"))
  (bind _returnvalue (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Mesh`) 0 null "None"))'''
new_swap = '''  (if (`KismetMathLibrary.RandomBool`)
    (`SkeletalMeshComponent.SetSkeletalMeshAsset` (`self.Mesh`) "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple"))
  (`SkeletalMeshComponent.SetAnimationMode` (`self.Mesh`) "AnimationBlueprint" true)
  (`SkeletalMeshComponent.SetAnimInstanceClass` (`self.Mesh`) "/Game/Pedestrians/ABP_NPCLocomotion.ABP_NPCLocomotion_C")
  (bind _returnvalue (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Mesh`) 0 null "None"))'''
if "ABP_NPCLocomotion" not in ped_dsl:
    if old_swap not in ped_dsl:
        raise RuntimeError("pedestrian mesh swap block not found")
    ped_dsl = ped_dsl.replace(old_swap, new_swap)
write(ped_path, ped_dsl)

# --- traffic car seat variables and driver spawn ---
car_path = "/Game/Traffic/BP_TrafficCar"
car_bp = a.load_asset(car_path)
existing = set()
try:
    existing = set(str(x) for x in b.get_blueprint_variable_names(car_bp))
except Exception:
    existing = set()
needed = {
    "SeatOffset": b.get_struct_type(u.Vector.static_struct()),
    "SeatRotation": b.get_struct_type(u.Rotator.static_struct()),
    "SeatScale": b.get_basic_type_by_name("float"),
}
for name, typed in needed.items():
    if name not in existing:
        b.add_member_variable(car_bp, name, typed)
        try:
            b.set_blueprint_variable_instance_editable(car_bp, name, True)
        except Exception:
            pass
b.compile_blueprint(car_bp)
car_cdo = u.get_default_object(a.load_blueprint_class(car_path))
car_cdo.modify()
car_cdo.set_editor_property("seat_offset", u.Vector(18.0, -36.0, 6.0))
car_cdo.set_editor_property("seat_rotation", u.Rotator(0.0, -90.0, 0.0))
car_cdo.set_editor_property("seat_scale", 0.92)
a.save_loaded_asset(car_bp, False)

car_dsl = read(car_path)
old_driver = '''  (bind _returnvalue_2 (`|AddComponentByClass` self "/Script/Engine.SkeletalMeshComponent" false (`KismetMathLibrary.MakeTransform` (18.0 -32.0 62.0))))
  (if (`KismetMathLibrary.RandomBool`)
    (`SkeletalMeshComponent.SetSkeletalMeshAsset` _returnvalue_2 "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple")
    (else
      (`SkeletalMeshComponent.SetSkeletalMeshAsset` _returnvalue_2 "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")))
  (`SceneComponent.SetWorldScale3D` _returnvalue_2 (0.72 0.72 0.72)))'''
new_driver = '''  (bind driver (`|AddComponentByClass` self "/Script/Engine.SkeletalMeshComponent" false (`KismetMathLibrary.MakeTransform` (`self.SeatOffset`) (`self.SeatRotation`) (`KismetMathLibrary.MakeVector` (`self.SeatScale`) (`self.SeatScale`) (`self.SeatScale`)))))
  (if (`KismetMathLibrary.RandomBool`)
    (`SkeletalMeshComponent.SetSkeletalMeshAsset` driver "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple")
    (else
      (`SkeletalMeshComponent.SetSkeletalMeshAsset` driver "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")))
  (`SceneComponent.K2_AttachToComponent` driver (`self.Mesh`) "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
  (`SceneComponent.K2_SetRelativeLocation` driver (`self.SeatOffset`) false true)
  (`SceneComponent.K2_SetRelativeRotation` driver (`self.SeatRotation`) false true)
  (`SceneComponent.SetRelativeScale3D` driver (`KismetMathLibrary.MakeVector` (`self.SeatScale`) (`self.SeatScale`) (`self.SeatScale`)))
  (`PrimitiveComponent.SetCollisionEnabled` driver "NoCollision")
  (`PrimitiveComponent.SetCollisionProfileName` driver "NoCollision" false)
  (`SkeletalMeshComponent.SetAnimationMode` driver "AnimationSingleNode" true)
  (`SkeletalMeshComponent.PlayAnimation` driver "/Game/Traffic/MM_DriverSit.MM_DriverSit" true))'''
if "MM_DriverSit" not in car_dsl:
    if old_driver not in car_dsl:
        raise RuntimeError("traffic driver spawn block not found:\n" + car_dsl[:1500])
    car_dsl = car_dsl.replace(old_driver, new_driver)
write(car_path, car_dsl)

for path in [
    "/Game/Pedestrians/ABP_NPCLocomotion",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_Population",
    "/Game/Vehicles/BP_Silverline",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
]:
    status = b.compile_blueprint(a.load_asset(path))
    log("compiled " + path + " " + str(status))

# Confirm defaults
ped_cdo = u.get_default_object(a.load_blueprint_class(ped_path))
mesh = ped_cdo.get_editor_property("mesh")
log("PED anim=" + str(mesh.get_editor_property("anim_class")))
log("PED mode=" + str(mesh.get_editor_property("animation_mode")))
log("PED tickopt=" + str(mesh.get_editor_property("visibility_based_anim_tick_option")))
car_cdo = u.get_default_object(a.load_blueprint_class(car_path))
log("CAR seat=" + str(car_cdo.get_editor_property("seat_offset")) + " rot=" + str(car_cdo.get_editor_property("seat_rotation")) + " scale=" + str(car_cdo.get_editor_property("seat_scale")))
log("DIRTYMAPS " + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
log("done")
