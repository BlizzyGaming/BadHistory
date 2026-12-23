"""Inspect sports-car material parameters and pawn defaults for traffic cars."""
import unreal as u

a = u.EditorAssetLibrary


def log(msg):
    u.log("T6M " + str(msg)[:800])


for path in [
    "/Game/Vehicles/SportsCar/Materials/MI_SportsCarBody",
    "/Game/Vehicles/SportsCar/Materials/M_SportsCarBase",
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
]:
    asset = a.load_asset(path)
    log("asset " + path + " " + str(asset))

mi = a.load_asset("/Game/Vehicles/SportsCar/Materials/MI_SportsCarBody")
try:
    names = u.MaterialEditingLibrary.get_vector_parameter_names(mi)
    log("vector params " + str(names))
except Exception as exc:
    log("vector FAIL " + repr(exc))
try:
    names = u.MaterialEditingLibrary.get_scalar_parameter_names(mi)
    log("scalar params " + str(names))
except Exception as exc:
    log("scalar FAIL " + repr(exc))

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase", "", False)).get_editor_property("dsl")
open(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\BP_VehicleAdvPawnBase_t6.txt", "w", encoding="utf8").write(dsl)
log("pawn dsl " + str(len(dsl)))

silver = u.get_default_object(a.load_blueprint_class("/Game/Vehicles/BP_Silverline"))
mesh = silver.get_editor_property("mesh")
log("silver mats " + str(mesh.get_materials()))
