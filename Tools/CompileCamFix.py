"""Compile camera and traffic Blueprints after PIE. Does not save maps."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary

def log(msg):
    u.log("CAMCOMP " + str(msg))

for path in [
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Traffic/BP_TrafficLane",
    "/Game/Traffic/BP_StopSign",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/ABP_NPCLocomotion",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
]:
    status = b.compile_blueprint(a.load_asset(path))
    log(path + " " + str(status))

log("pitch=" + str(a.does_asset_exist("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")))
log("dirty=" + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
log("in_play=" + str(u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()))
log("done")
