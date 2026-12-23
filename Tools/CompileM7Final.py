"""Compile Milestone 7 Blueprints after polish."""
import unreal as u

paths = [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_Weapon_M1911",
    "/Game/Combat/BP_Weapon_Revolver",
    "/Game/Combat/BP_Weapon_Shotgun",
    "/Game/Combat/BP_Weapon_Rifle",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_CombatTestArea",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Vehicles/BP_Silverline",
]
failed = 0
for path in paths:
    bp = u.EditorAssetLibrary.load_asset(path)
    ok = u.BlueprintEditorLibrary.compile_blueprint(bp) if bp else False
    u.log("M7CF " + path + " " + str(ok))
    if not ok:
        failed += 1
u.log("M7CF failed=" + str(failed))
