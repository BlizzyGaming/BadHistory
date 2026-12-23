"""Build Milestone 7 combat, weapons, health, NPC reactions, and HUD. Saves in the open editor."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
tools = u.AssetToolsHelpers.get_asset_tools()


def log(msg):
    u.log("M7 " + str(msg))


def ensure_folder(path):
    if not a.does_directory_exist(path):
        a.make_directory(path)


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_m7.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    return canonical


def type_of(kind):
    if kind == "vector":
        return b.get_struct_type(u.Vector.static_struct())
    if kind == "rotator":
        return b.get_struct_type(u.Rotator.static_struct())
    if kind == "actor":
        return b.get_object_reference_type(u.Actor.static_class())
    if kind == "mesh":
        return b.get_object_reference_type(u.SkeletalMeshComponent.static_class())
    if kind == "static":
        return b.get_object_reference_type(u.StaticMeshComponent.static_class())
    if kind == "spring":
        return b.get_object_reference_type(u.SpringArmComponent.static_class())
    if kind == "camera":
        return b.get_object_reference_type(u.CameraComponent.static_class())
    if kind == "weapon":
        return b.get_object_reference_type(a.load_blueprint_class("/Game/Combat/BP_Weapon"))
    if kind == "director":
        return b.get_object_reference_type(a.load_blueprint_class("/Game/Combat/BP_CombatDirector"))
    return b.get_basic_type_by_name(kind)


def add_vars(path, groups):
    bp = a.load_asset(path)
    existing = set()
    try:
        existing = set(str(x) for x in b.list_member_variable_names(bp))
    except Exception:
        try:
            existing = set(str(x) for x in b.get_blueprint_variable_names(bp))
        except Exception:
            existing = set()
    for kind, names in groups.items():
        typed = type_of(kind)
        for name in names.split():
            if name in existing:
                continue
            try:
                b.add_member_variable(bp, name, typed)
            except Exception as exc:
                log("var skip " + path + " " + name + " " + repr(exc))
            try:
                b.set_blueprint_variable_instance_editable(bp, name, True)
            except Exception:
                pass
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)


def create_bp(name, folder, parent):
    path = folder + "/" + name
    if not a.does_asset_exist(path):
        factory = u.BlueprintFactory()
        factory.set_editor_property("parent_class", parent)
        bp = tools.create_asset(name, folder, u.Blueprint, factory)
        a.save_loaded_asset(bp)
        log("created " + path)
    return path


def make_key(name):
    key = u.Key()
    try:
        key.set_editor_property("key_name", name)
    except Exception:
        key = u.Key(name)
    return key


def mapped_keys(imc, action_name):
    found = []
    data = imc.get_editor_property("default_key_mappings")
    for mapping in data.get_editor_property("mappings"):
        action = mapping.get_editor_property("action")
        if action and action.get_name() == action_name:
            key = mapping.get_editor_property("key")
            try:
                found.append(str(key.get_editor_property("key_name")))
            except Exception:
                found.append(str(key))
    return found


def apply_pose(pose, bone, pitch, yaw, roll):
    xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
    extra = u.Rotator(float(pitch), float(yaw), float(roll)).quaternion()
    new_rot = xf.rotation * extra
    new_xf = u.Transform(xf.translation, new_rot.rotator(), xf.scale3d)
    result = u.AnimPoseExtensions.set_bone_pose(pose, new_xf, bone, u.AnimPoseSpaces.LOCAL)
    return result if result else pose


def bake_pose(dest, source, edits):
    if a.does_asset_exist(dest):
        a.delete_asset(dest)
    if not a.duplicate_asset(source, dest):
        raise RuntimeError("could not duplicate " + dest)
    seq = a.load_asset(dest)
    src = a.load_asset(source)
    opts = u.AnimPoseEvaluationOptions()
    pose = u.AnimPoseExtensions.get_anim_pose_at_time(src, 0.0, opts)
    for bone, pitch, yaw, roll in edits:
        pose = apply_pose(pose, bone, pitch, yaw, roll)
    ctrl = seq.controller
    ctrl.open_bracket("Bake combat pose", True)
    try:
        ctrl.set_frame_rate(u.FrameRate(30, 1))
    except Exception:
        pass
    try:
        ctrl.resize_number_of_frames(2)
    except Exception:
        try:
            ctrl.set_number_of_frames(u.FrameNumber(2))
        except Exception:
            pass
    bone_names = [str(name) for name in u.AnimPoseExtensions.get_bone_names(pose)]
    wrote = 0
    for bone in bone_names:
        xf = u.AnimPoseExtensions.get_bone_pose(pose, bone, u.AnimPoseSpaces.LOCAL)
        name = u.Name(bone)
        try:
            ctrl.add_bone_curve(name)
        except Exception:
            pass
        if ctrl.set_bone_track_keys(name, [xf.translation, xf.translation], [xf.rotation, xf.rotation], [xf.scale3d, xf.scale3d]):
            wrote += 1
    ctrl.close_bracket(True)
    a.save_loaded_asset(seq, False)
    log("baked " + dest + " bones=" + str(wrote))
    return dest


def make_montage(dest, sequence_path):
    if a.does_asset_exist(dest):
        a.delete_asset(dest)
    if not a.duplicate_asset("/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Fire_Montage", dest):
        raise RuntimeError("could not duplicate montage " + dest)
    mont = a.load_asset(dest)
    seq = a.load_asset(sequence_path)
    changed = False
    try:
        tracks = mont.get_editor_property("slot_anim_tracks")
        new_tracks = []
        for track in tracks:
            try:
                track.set_editor_property("slot_name", "DefaultSlot")
            except Exception:
                pass
            try:
                anim_track = track.get_editor_property("anim_track")
                segs = anim_track.get_editor_property("anim_segments")
                new_segs = []
                for seg in segs:
                    try:
                        seg.set_editor_property("anim_reference", seq)
                    except Exception:
                        try:
                            seg.set_editor_property("anim_sequence", seq)
                        except Exception:
                            pass
                    try:
                        length = seq.get_editor_property("sequence_length")
                        seg.set_editor_property("anim_end_time", length)
                    except Exception:
                        pass
                    new_segs.append(seg)
                try:
                    anim_track.set_editor_property("anim_segments", new_segs)
                    track.set_editor_property("anim_track", anim_track)
                except Exception:
                    pass
            except Exception as exc:
                log("montage track skip " + dest + " " + repr(exc))
            new_tracks.append(track)
        mont.set_editor_property("slot_anim_tracks", new_tracks)
        changed = True
    except Exception as exc:
        log("montage edit fail " + dest + " " + repr(exc))
    a.save_loaded_asset(mont, False)
    tracks = mont.get_editor_property("slot_anim_tracks")
    log("montage " + dest + " changed=" + str(changed) + " tracks=" + str(tracks))
    return dest


# --- folders ---
for folder in ["/Game/Combat", "/Game/Combat/Input", "/Game/Combat/Anims", "/Game/Combat/Audio"]:
    ensure_folder(folder)

# --- placeholder combat poses ---
bake_pose(
    "/Game/Combat/Anims/MM_CombatIdle",
    "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle",
    [
        ("upperarm_l", 18, 28, -18),
        ("upperarm_r", 18, -28, 18),
        ("lowerarm_l", 0, 42, -8),
        ("lowerarm_r", 0, -42, 8),
        ("spine_01", 6, 0, 0),
    ],
)
bake_pose(
    "/Game/Combat/Anims/MM_CombatBlock",
    "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle",
    [
        ("upperarm_l", 55, 18, -40),
        ("upperarm_r", 55, -18, 40),
        ("lowerarm_l", 0, 70, -10),
        ("lowerarm_r", 0, -70, 10),
        ("spine_01", 8, 0, 0),
        ("head", -6, 0, 0),
    ],
)

make_montage("/Game/Combat/Anims/AM_Punch_L", "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_01")
make_montage("/Game/Combat/Anims/AM_Punch_R", "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_02")
make_montage("/Game/Combat/Anims/AM_Punch_Combo", "/Game/Characters/Mannequins/Anims/Unarmed/Attack/MM_Attack_03")
make_montage("/Game/Combat/Anims/AM_Block", "/Game/Combat/Anims/MM_CombatBlock")
make_montage("/Game/Combat/Anims/AM_CombatIdle", "/Game/Combat/Anims/MM_CombatIdle")
make_montage("/Game/Combat/Anims/AM_Pistol_Fire", "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Fire")
make_montage("/Game/Combat/Anims/AM_Pistol_Reload", "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload")
make_montage("/Game/Combat/Anims/AM_Pistol_Equip", "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Equip")
make_montage("/Game/Combat/Anims/AM_Pistol_Dry", "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_DryFire")
make_montage("/Game/Combat/Anims/AM_Rifle_Fire", "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Fire")
make_montage("/Game/Combat/Anims/AM_Rifle_Reload", "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Reload")
make_montage("/Game/Combat/Anims/AM_Rifle_Equip", "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Equip")
make_montage("/Game/Combat/Anims/AM_HitReact", "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Med_01")
make_montage("/Game/Combat/Anims/AM_Death", "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01")

# --- input ---
def ensure_action(name, value_type):
    path = "/Game/Combat/Input/" + name
    if not a.does_asset_exist(path):
        factory = u.InputAction_Factory()
        asset = tools.create_asset(name, "/Game/Combat/Input", u.InputAction, factory)
        a.save_loaded_asset(asset)
        log("created " + path)
    action = a.load_asset(path)
    try:
        action.set_editor_property("value_type", value_type)
    except Exception as exc:
        log("action type skip " + name + " " + repr(exc))
    a.save_loaded_asset(action, False)
    return path

ensure_action("IA_Attack", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Aim", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Reload", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Holster", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Weapon1", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Weapon2", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Weapon3", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Weapon4", u.InputActionValueType.BOOLEAN)
ensure_action("IA_Weapon5", u.InputActionValueType.BOOLEAN)

imc_path = "/Game/Combat/Input/IMC_Combat"
if not a.does_asset_exist(imc_path):
    factory = u.InputMappingContext_Factory()
    imc = tools.create_asset("IMC_Combat", "/Game/Combat/Input", u.InputMappingContext, factory)
    a.save_loaded_asset(imc)
    log("created IMC_Combat")
imc = a.load_asset(imc_path)
maps = [
    ("IA_Attack", "LeftMouseButton"),
    ("IA_Aim", "RightMouseButton"),
    ("IA_Reload", "R"),
    ("IA_Holster", "H"),
    ("IA_Weapon1", "One"),
    ("IA_Weapon2", "Two"),
    ("IA_Weapon3", "Three"),
    ("IA_Weapon4", "Four"),
    ("IA_Weapon5", "Five"),
]
for action_name, key_name in maps:
    if key_name not in mapped_keys(imc, action_name):
        imc.map_key(a.load_asset("/Game/Combat/Input/" + action_name), make_key(key_name))
        log("mapped " + action_name + " " + key_name)
a.save_loaded_asset(imc, False)

# --- blueprints ---
weapon_path = create_bp("BP_Weapon", "/Game/Combat", u.Actor)
fx_path = create_bp("BP_CombatFX", "/Game/Combat", u.Actor)
dir_path = create_bp("BP_CombatDirector", "/Game/Combat", u.Actor)
hostile_path = create_bp("BP_HostileNPC", "/Game/Combat", u.Character)
test_path = create_bp("BP_CombatTestArea", "/Game/Combat", u.Actor)

add_vars(weapon_path, {
    "int": "SlotIndex Category",
    "float": "Damage FireRate ReloadTime Range Accuracy Recoil",
    "int": "MagSize",
    "string": "WeaponName FireSound",
    "static": "BodyMesh BarrelMesh",
    "bool": "RiflePose",
})
add_vars(fx_path, {
    "float": "Life Left",
    "static": "FlashMesh",
})
add_vars(dir_path, {
    "vector": "DangerPoint",
    "float": "DangerUntil DangerRadius VehicleDamage VehicleHitSpeed CleanupRange",
    "int": "DangerKind",
    "bool": "DebugCombat",
})
add_vars(hostile_path, {
    "int": "NpcRole WeaponSlot Personality Difficulty",
    "float": "MaxHealth Health DetectRange AttackRange FireRange ReactionDelay AttackDelay Accuracy DamageScale WalkPace CombatUntil NextAttack ReloadUntil HitUntil DeadUntil LastSeen",
    "int": "LoadedAmmo ReserveAmmo MagSize",
    "bool": "bDead Armed Reloading",
    "vector": "HomePoint",
    "actor": "TargetActor",
    "static": "GunMesh",
})
add_vars(test_path, {
    "int": "HostileCount",
    "float": "SpawnRadius",
    "vector": "SpawnA SpawnB SpawnC",
    "bool": "SpawnArmed",
})

# character / npc / hud / traffic / population / city / controller
char_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
add_vars(char_path, {
    "float": "MaxHealth Health NextAttack ComboUntil ReloadUntil EquipUntil HitUntil DeadUntil DamageFlash AimAlpha RecoilPitch",
    "int": "WeaponSlot LastWeaponSlot LoadedAmmo ReserveAmmo MagSize ComboIndex",
    "bool": "bDead Blocking Aiming Holstered Reloading Equipping",
    "float": "WeaponDamage FireRate ReloadTime WeaponRange Accuracy Recoil",
    "string": "WeaponName",
    "static": "GunBody GunBarrel",
    "spring": "AimBoom",
    "camera": "AimCamera",
})
add_vars("/Game/Pedestrians/BP_Pedestrian", {
    "float": "MaxHealth Health HitUntil DeadUntil PanicDelay CombatHold",
    "bool": "bDead",
    "int": "NpcRole",
})
add_vars("/Game/Traffic/BP_TrafficCar", {
    "float": "CombatReactUntil CombatHold",
    "int": "CombatReactMode",
})
add_vars("/Game/Pedestrians/BP_Population", {
    "float": "VehicleDamage",
})

log("assets ready")
