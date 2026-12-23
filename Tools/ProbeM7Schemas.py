"""Probe DSL schemas, sockets, bones, and remaining material slots."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
lines = []


def log(msg):
    lines.append(str(msg))
    u.log("M7S " + str(msg))


def try_call(name, args):
    try:
        result = d.call_method(name, args)
        log("CALL " + name + " " + str(args) + " -> " + str(result)[:2000])
        return result
    except Exception as exc:
        log("CALL fail " + name + " " + str(args) + " " + repr(exc))
        return None


for args in [
    ("GameplayStatics.PlaySoundAtLocation",),
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "GameplayStatics.PlaySoundAtLocation"),
    ("GameplayStatics.PlaySoundAtLocation", "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"),
]:
    try_call("GetNodeSchema", args)
    try_call("GetFunctionSchema", args)

for node in [
    "GameplayStatics.PlaySoundAtLocation",
    "GameplayStatics.SpawnSoundAtLocation",
    "SkeletalMeshComponent.SetAllBodiesSimulatePhysics",
    "SkeletalMeshComponent.SetAllBodiesBelowSimulatePhysics",
    "PrimitiveComponent.SetSimulatePhysics",
    "PrimitiveComponent.SetCollisionProfileName",
    "PrimitiveComponent.PutAllRigidBodiesToSleep",
    "SkeletalMeshComponent.PutAllRigidBodiesToSleep",
    "PrimitiveComponent.SetEnableGravity",
    "SkeletalMeshComponent.SetCollisionEnabled",
    "SceneComponent.DoesSocketExist",
    "SceneComponent.GetSocketLocation",
]:
    try_call("GetNodeSchema", (node,))

mesh = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
for sock_name in ["HandGrip_R", "weapon_r_muzzle"]:
    sock = mesh.find_socket(sock_name)
    if sock:
        for prop in ["socket_name", "bone_name", "relative_location", "relative_rotation", "relative_scale"]:
            try:
                log("SOCK " + sock_name + " " + prop + "=" + str(sock.get_editor_property(prop)))
            except Exception as exc:
                log("SOCK " + sock_name + " " + prop + " fail " + repr(exc))

skel = mesh.get_editor_property("skeleton")
try:
    bones = skel.get_editor_property("bone_tree")
    log("bone_tree count=" + str(len(bones)))
except Exception as exc:
    log("bone_tree fail " + repr(exc))

# Runtime bone names via a spawned component is hard in editor; use skeleton reference pose names if available
for attr in ["get_bone_names", "bone_names"]:
    log("skel has " + attr + "=" + str(hasattr(skel, attr)))

try:
    names = u.SkeletalMeshEditorSubsystem
    log("has SkeletalMeshEditorSubsystem")
except Exception as exc:
    log("no SkeletalMeshEditorSubsystem " + repr(exc))

# List skeleton sockets
try:
    socks = skel.get_editor_property("sockets")
    log("skel sockets=" + str(socks))
except Exception as exc:
    log("skel sockets fail " + repr(exc))

rifle = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Meshes/SM_Rifle")
mat = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Materials/M_Rifle")
if rifle and mat:
    rifle.set_material(1, mat)
    u.EditorAssetLibrary.save_loaded_asset(rifle, False)
    log("rifle slot1 assigned M_Rifle")

for name in ["put_all_rigid_bodies_to_sleep", "set_enable_gravity", "set_collision_profile_name", "wake_all_rigid_bodies"]:
    log("Prim has " + name + "=" + str(hasattr(u.PrimitiveComponent, name)))

# Shotgun preview
shot = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun")
if shot:
    try:
        box = shot.get_bounding_box()
        log("shot box " + str(box.min) + " " + str(box.max))
    except Exception as exc:
        log("shot box fail " + repr(exc))

(out / "M7SchemaProbe.txt").write_text("\n".join(lines), encoding="utf8")
u.log("M7S schema probe written")
