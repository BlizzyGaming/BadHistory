"""Inspect vehicle parent defaults and Blueprint schemas needed for traffic."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)


def log(msg):
    u.log("T6 " + str(msg)[:700])


sport = a.load_blueprint_class("/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar")
cdo = u.get_default_object(sport)
for name in ["auto_possess_player", "auto_possess_ai", "ai_controller_class"]:
    try:
        log(name + "=" + str(cdo.get_editor_property(name)))
    except Exception as exc:
        log(name + " FAIL " + repr(exc))

mesh = cdo.get_editor_property("mesh")
log("mesh=" + str(mesh))
try:
    mats = mesh.get_materials()
    log("mats=" + str(mats))
except Exception as exc:
    log("mats FAIL " + repr(exc))

move = cdo.get_editor_property("vehicle_movement_component")
log("move=" + str(move))

for path in [
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/Vehicles/BP_Silverline",
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
    log("READ " + path + " " + str(len(dsl)))
    open(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\\" + path.split("/")[-1] + "_t6.txt", "w", encoding="utf8").write(dsl)

for name in [
    "ChaosVehicleMovementComponent.SetThrottleInput",
    "ChaosVehicleMovementComponent.SetBrakeInput",
    "ChaosVehicleMovementComponent.SetSteeringInput",
    "ChaosVehicleMovementComponent.SetHandbrakeInput",
    "ChaosVehicleMovementComponent.SetTargetGear",
    "ChaosWheeledVehicleMovementComponent.SetUseAutomaticGears",
    "Pawn.SpawnDefaultController",
    "Actor.GetActorForwardVector",
    "KismetSystemLibrary.SphereTraceSingle",
    "KismetSystemLibrary.LineTraceSingle",
    "PrimitiveComponent.CreateDynamicMaterialInstance",
    "MaterialInstanceDynamic.SetVectorParameterValue",
    "SkeletalMeshComponent.SetSkeletalMeshAsset",
    "Actor.AddComponentByClass",
]:
    try:
        schema = d.call_method("Schema", ("/Game/Vehicles/BP_Silverline", name))
        log("SCHEMA " + name + " " + str(schema)[:400])
    except Exception as exc:
        log("SCHEMA " + name + " FAIL " + repr(exc))
