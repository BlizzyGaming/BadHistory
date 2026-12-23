"""Probe controller methods, Blueprint schemas, blend-space speeds, and car size."""
import unreal as u

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("PROBE2 " + str(msg)[:1000])


idle = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
ctrl = idle.controller
log("CTRL methods " + ",".join([n for n in dir(ctrl) if not n.startswith("_")]))

bs = a.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run")
try:
    samples = bs.get_editor_property("sample_data")
    log("SAMPLES " + str(len(samples)))
    for sample in samples:
        try:
            anim = sample.get_editor_property("animation")
            val = sample.get_editor_property("sample_value")
            log("SAMPLE " + str(anim) + " " + str(val))
        except Exception as exc:
            log("SAMPLE FAIL " + repr(exc) + " " + str(sample))
except Exception as exc:
    log("SAMPLES FAIL " + repr(exc))

# Car size from physics asset or imported mesh
mesh = a.load_asset("/Game/Vehicles/SportsCar/SKM_SportsCar")
try:
    log("imported bounds " + str(mesh.get_editor_property("imported_bounds")))
except Exception as exc:
    log("imported_bounds FAIL " + repr(exc))
try:
    log("extended bounds " + str(mesh.get_editor_property("extended_bounds")))
except Exception as exc:
    log("extended_bounds FAIL " + repr(exc))
try:
    log("positive bounds " + str(mesh.get_editor_property("positive_bounds_extension")))
except Exception as exc:
    log("pos bounds FAIL " + repr(exc))

# Spawn a sports car in the editor world and measure
world = u.EditorLevelLibrary.get_editor_world()
log("WORLD " + str(world))
cls = a.load_blueprint_class("/Game/Traffic/BP_TrafficCar")
actor = u.EditorLevelLibrary.spawn_actor_from_class(cls, u.Vector(0, 0, 200), u.Rotator(0, 0, 0))
log("SPAWN " + str(actor))
if actor:
    try:
        origin, extent = actor.get_actor_bounds(False)
        log("ACTORBOUNDS origin=" + str(origin) + " extent=" + str(extent))
    except Exception as exc:
        log("ACTORBOUNDS FAIL " + repr(exc))
    meshc = actor.get_editor_property("mesh")
    try:
        origin, extent, radius = u.SystemLibrary.get_component_bounds(meshc)
        log("COMPBOUNDS origin=" + str(origin) + " extent=" + str(extent) + " r=" + str(radius))
    except Exception as exc:
        log("COMPBOUNDS FAIL " + repr(exc))
    actor.destroy_actor()
    log("DESTROYED temp car")

for bp, names in [
    ("/Game/Pedestrians/BP_Pedestrian", [
        "SkeletalMeshComponent.SetAnimInstanceClass",
        "SkeletalMeshComponent.SetAnimationMode",
        "SkeletalMeshComponent.SetAnimClass",
        "SkeletalMeshComponent.PlayAnimation",
        "SkeletalMeshComponent.OverrideAnimationData",
        "SkeletalMeshComponent.SetCollisionEnabled",
        "PrimitiveComponent.SetCollisionEnabled",
        "SceneComponent.SetRelativeLocation",
        "SceneComponent.SetRelativeRotation",
        "SceneComponent.K2_AttachToComponent",
        "SkeletalMeshComponent.GetAnimInstance",
        "AnimInstance.GetOwningComponent",
    ]),
    ("/Game/Traffic/BP_TrafficCar", [
        "SkeletalMeshComponent.SetAnimInstanceClass",
        "SkeletalMeshComponent.SetAnimationMode",
        "SkeletalMeshComponent.PlayAnimation",
        "SkeletalMeshComponent.OverrideAnimationData",
        "PrimitiveComponent.SetCollisionEnabled",
        "PrimitiveComponent.SetCollisionProfileName",
        "SceneComponent.SetRelativeLocation",
        "SceneComponent.SetRelativeRotation",
        "SceneComponent.K2_AttachToComponent",
        "SceneComponent.SetRelativeScale3D",
        "Actor.AddComponentByClass",
        "SkeletalMeshComponent.SetSkeletalMeshAsset",
    ]),
]:
    for name in names:
        try:
            schema = d.call_method("Schema", (bp, name))
            log("SCHEMA " + name + " " + str(schema)[:500])
        except Exception as exc:
            log("SCHEMA " + name + " FAIL " + repr(exc))

log("done")
