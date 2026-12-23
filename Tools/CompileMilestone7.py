"""Compile Milestone 7 and related Blueprints after Play."""
import unreal as u

b = u.BlueprintEditorLibrary
a = u.EditorAssetLibrary
paths = [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_Population",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatTestArea",
]
failed = 0
for path in paths:
    bp = a.load_asset(path)
    if not bp:
        u.log("M7C missing " + path)
        failed += 1
        continue
    status = b.compile_blueprint(bp)
    u.log("M7C " + path + " compile=" + str(status))
    if not status:
        failed += 1
u.log("M7C failed=" + str(failed))
