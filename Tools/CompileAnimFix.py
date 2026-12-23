"""Compile the animation-fix Blueprints after PIE. Does not save maps."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary

def log(msg):
    u.log("M6COMP " + str(msg))

for path in [
    "/Game/Pedestrians/ABP_NPCLocomotion",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Vehicles/BP_VegasMode",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode",
    "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
]:
    status = b.compile_blueprint(a.load_asset(path))
    log(path + " " + str(status))

log("sit=" + str(a.does_asset_exist("/Game/Traffic/MM_DriverSit")))
log("abp=" + str(a.does_asset_exist("/Game/Pedestrians/ABP_NPCLocomotion")))
ped = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
mesh = ped.get_editor_property("mesh")
log("ped anim=" + str(mesh.get_editor_property("anim_class")))
car = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficCar"))
log("seat " + str(car.get_editor_property("seat_offset")) + " " + str(car.get_editor_property("seat_rotation")) + " " + str(car.get_editor_property("seat_scale")))
log("dirty=" + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
log("done")
