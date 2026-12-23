"""Probe ragdoll velocity and sleep Blueprint nodes."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for name in [
    "PrimitiveComponent.SetPhysicsLinearVelocity",
    "PrimitiveComponent.SetAllPhysicsLinearVelocity",
    "PrimitiveComponent.SetPhysicsAngularVelocityInDegrees",
    "PrimitiveComponent.SetAllPhysicsAngularVelocityInDegrees",
    "PrimitiveComponent.PutRigidBodyToSleep",
    "SkeletalMeshComponent.SetAllBodiesPhysicsBlendWeight",
    "SkeletalMeshComponent.SetAllBodiesBelowSimulatePhysics",
    "PrimitiveComponent.SetCollisionResponseToChannel",
]:
    try:
        schema = d.call_method("Schema", (name,))
        u.log("M7PV " + name + " OK " + str(schema)[:400])
    except Exception as exc:
        u.log("M7PV " + name + " FAIL " + str(exc)[:240])
