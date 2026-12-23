"""Compile realism-pass Blueprints and default blood level to Medium."""
import unreal as u

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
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
    "/Game/Combat/BP_CombatShot",
    "/Game/Combat/BP_CombatTestArea",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Vehicles/BP_Silverline",
]
failed = 0
for path in paths:
    bp = a.load_asset(path)
    ok = b.compile_blueprint(bp) if bp else False
    u.log("M7RC " + path + " " + str(ok))
    if not ok:
        failed += 1
    if bp:
        a.save_loaded_asset(bp, False)

director = a.load_asset("/Game/Combat/BP_CombatDirector")
try:
    u.get_default_object(director.generated_class()).set_editor_property("blood_level", 2)
    a.save_loaded_asset(director, False)
    u.log("M7RC director cdo blood=2")
except Exception as exc:
    u.log("M7RC director cdo fail " + str(exc))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
u.log("M7RC map=" + str(world.get_path_name() if world else None))
if world and "L_LasVegas_Prototype" not in world.get_path_name():
    u.get_editor_subsystem(u.LevelEditorSubsystem).load_level("/Game/LasVegas/Maps/L_LasVegas_Prototype")
    u.log("M7RC loaded vegas")

# Placed director instances
try:
    actors = u.GameplayStatics.get_all_actors_of_class(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(), a.load_blueprint_class("/Game/Combat/BP_CombatDirector"))
    for actor in actors:
        actor.set_editor_property("blood_level", 2)
        u.log("M7RC placed director blood=2 " + actor.get_name())
except Exception as exc:
    u.log("M7RC placed director fail " + str(exc))

u.log("M7RC failed=" + str(failed))
