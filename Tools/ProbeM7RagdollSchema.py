"""Dump DSL Schema for audio, ragdoll, and physics asset damping."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
lines = []


def log(msg):
    lines.append(str(msg))
    u.log("M7R " + str(msg)[:400])


bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
for name in [
    "GameplayStatics.PlaySoundAtLocation",
    "GameplayStatics.SpawnSoundAtLocation",
    "GameplayStatics.PlaySound2D",
    "SkeletalMeshComponent.SetAllBodiesSimulatePhysics",
    "SkeletalMeshComponent.SetAllBodiesBelowSimulatePhysics",
    "SkeletalMeshComponent.SetAllBodiesPhysicsBlendWeight",
    "PrimitiveComponent.SetSimulatePhysics",
    "PrimitiveComponent.SetCollisionProfileName",
    "PrimitiveComponent.SetCollisionEnabled",
    "PrimitiveComponent.SetEnableGravity",
    "PrimitiveComponent.PutAllRigidBodiesToSleep",
    "PrimitiveComponent.SetLinearDamping",
    "PrimitiveComponent.SetAngularDamping",
    "PrimitiveComponent.WakeAllRigidBodies",
    "SkeletalMeshComponent.SetCollisionEnabled",
    "SceneComponent.GetSocketLocation",
    "SceneComponent.K2_GetComponentLocation",
    "SceneComponent.GetForwardVector",
    "SceneComponent.GetRightVector",
    "Actor.SetActorEnableCollision",
    "Controller.StopMovement",
    "Controller.UnPossess",
    "Pawn.DetachFromControllerPendingDestroy",
    "SkeletalMeshComponent.SetAnimationMode",
    "SkeletalMeshComponent.Stop",
    "SkeletalMeshComponent.SetPlayRate",
    "KismetMathLibrary.SelectString",
]:
    try:
        schema = d.call_method("Schema", (bp, name))
        log("---- " + name)
        log(str(schema))
    except Exception as exc:
        log("---- " + name + " FAIL " + repr(exc))

pa = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Rigs/PA_Mannequin")
log("PA loaded=" + str(bool(pa)))
if pa:
    for prop in ["skeletal_body_setups", "SkeletalBodySetups", "constraint_setup"]:
        try:
            val = pa.get_editor_property(prop)
            log("PA " + prop + " type=" + str(type(val)) + " len=" + str(len(val) if hasattr(val, "__len__") else val))
        except Exception as exc:
            log("PA " + prop + " fail " + repr(exc))
    try:
        bodies = pa.get_editor_property("skeletal_body_setups")
        for body in bodies:
            name = body.get_editor_property("bone_name")
            try:
                ld = body.get_editor_property("linear_damping")
                ad = body.get_editor_property("angular_damping")
            except Exception:
                ld = ad = "?"
            log("BODY " + str(name) + " lin=" + str(ld) + " ang=" + str(ad))
    except Exception as exc:
        log("bodies fail " + repr(exc))

mesh = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
# bone names via editor subsystem
try:
    sub = u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
    log("sub=" + str(sub))
except Exception as exc:
    log("sub fail " + repr(exc))

skel = mesh.get_editor_property("skeleton")
try:
    ref = skel.get_editor_property("reference_skeleton")
    log("refskel=" + str(ref))
except Exception as exc:
    log("refskel fail " + repr(exc))

(out / "M7RagdollSchema.txt").write_text("\n".join(lines), encoding="utf8")
u.log("M7R schema written")
