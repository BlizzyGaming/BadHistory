import unreal as u
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
bp = "/Game/Combat/BP_CombatShot"
for node in [
    "KismetSystemLibrary.GetObjectName",
    "KismetSystemLibrary.GetDisplayName",
    "GameplayStatics.GetSurfaceType",
    "Actor.SetActorEnableCollision",
    "Actor.SetActorTickInterval",
    "PrimitiveComponent.GetMaterial",
    "KismetMathLibrary.EqualEqual_ByteByte",
]:
    try:
        schema = d.call_method("Schema", (bp, node))
        u.log("M7O " + node + " " + str(schema).replace("\n", " ")[:320])
    except Exception as exc:
        u.log("M7O fail " + node + " " + str(exc)[:180])
