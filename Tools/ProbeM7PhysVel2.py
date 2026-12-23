"""Probe ragdoll velocity nodes after PIE stops."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/Pedestrians/BP_Pedestrian"
for name in [
    "PrimitiveComponent.SetPhysicsLinearVelocity",
    "PrimitiveComponent.SetAllPhysicsLinearVelocity",
    "PrimitiveComponent.SetPhysicsAngularVelocityInDegrees",
    "PrimitiveComponent.SetAllPhysicsAngularVelocityInDegrees",
    "PrimitiveComponent.PutRigidBodyToSleep",
    "SkeletalMeshComponent.SetAllBodiesPhysicsBlendWeight",
]:
    try:
        schema = d.call_method("Schema", (bp, name))
        u.log("M7PV2 " + name + " OK " + str(schema).replace("\n", " ")[:350])
    except Exception as exc:
        u.log("M7PV2 " + name + " FAIL " + str(exc)[:240])
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("M7PV2 in_play=" + str(level.is_in_play_in_editor()))
