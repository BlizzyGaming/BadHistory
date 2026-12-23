import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
u.log("M7R pie=" + str(level.is_in_play_in_editor()))

for node in [
    "KismetMathLibrary.MakeTransform",
    "Actor.GetOwner",
    "Actor.GetActorForwardVector",
    "Actor.K2_SetActorRotation",
    "GameplayStatics.GetSurfaceType",
    "KismetMathLibrary.MakeRotator",
    "SceneComponent.K2_SetWorldLocation",
    "SceneComponent.K2_SetWorldRotation",
    "PrimitiveComponent.SetCollisionEnabled",
    "Actor.SetLifeSpan",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7R " + node + " " + str(schema).replace("\n", " ")[:360])
    except Exception as exc:
        u.log("M7R fail " + node + " " + str(exc)[:180])

try:
    schema = d.call_method("Schema", (bp, "|SpawnActorFromClass"))
    u.log("M7R spawn " + str(schema).replace("\n", " ")[:400])
except Exception as exc:
    u.log("M7R spawn fail " + str(exc)[:180])

u.log("M7R PhysicalMaterialFactoryNew=" + str(hasattr(u, "PhysicalMaterialFactoryNew")))
u.log("M7R SurfaceType1=" + str(getattr(u.PhysicalSurface, "SURFACE_TYPE1", None)))
u.log("M7R done")
