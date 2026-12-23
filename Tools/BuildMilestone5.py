"""Patch the existing pedestrian Blueprints for remaining Milestone 5 gaps. Saves in the open editor."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M5 " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + ".txt")).write_text(canonical, encoding="utf8")
    b.compile_blueprint(bp)
    assert a.save_loaded_asset(bp, False)
    log("wrote " + path + " " + str(len(canonical)))
    return canonical


def set_defaults(path, values):
    cdo = u.get_default_object(a.load_blueprint_class(path))
    cdo.modify()
    for key, value in values.items():
        cdo.set_editor_property(key, value)
    assert a.save_loaded_asset(a.load_asset(path), False)
    log("defaults " + path)


set_defaults("/Game/Pedestrians/BP_Pedestrian", {
    "npc_role": 0,
    "pause_min": 1.6,
    "pause_max": 7.0,
    "look_range": 420.0,
})
set_defaults("/Game/Pedestrians/BP_WalkRoute", {
    "min_spawn_distance": 950.0,
    "view_spawn_distance": 3400.0,
})
set_defaults("/Game/Pedestrians/BP_Population", {
    "talk_duration": 4.25,
    "prompt_range": 270.0,
    "talk_leave_range": 395.0,
})

ped = read("/Game/Pedestrians/BP_Pedestrian")
old_pause = "(set `self.PauseUntil` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 1.6 7.0)))"
new_pause = "(set `self.PauseUntil` (+ _returnvalue (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.RandomFloatInRange` (`self.PauseMax`) (+ (`self.PauseMax`) 4.5)) (`KismetMathLibrary.RandomFloatInRange` (`self.PauseMin`) (`self.PauseMax`)) (`KismetMathLibrary.RandomBool`))))"
if old_pause not in ped:
    raise RuntimeError("Could not find pedestrian pause assignment")
ped = ped.replace(old_pause, new_pause, 1)
old_end = """                  (set `self.CheckTime` (+ _returnvalue 2.6)))))))))
    (set `self.LastSpeed` _returnvalue_7)))"""
new_end = """                  (set `self.CheckTime` (+ _returnvalue 2.6)))))))))
    (if (and (`self.Arrived`) _returnvalue_8 (< _returnvalue_4 (`self.LookRange`)) (== (`self.ReactionCode`) 0) (not (`self.Talking`)))
      (`self.K2_SetActorRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` _returnvalue_2 _returnvalue_5)))))
    (set `self.LastSpeed` _returnvalue_7)))"""
if old_end not in ped:
    raise RuntimeError("Could not find pedestrian tick ending")
ped = ped.replace(old_end, new_end, 1)
if "(set `self.NpcRole` 0)" not in ped:
    ped = ped.replace(
        "(set `self.Personality` (`KismetMathLibrary.RandomInteger` 4))",
        "(set `self.Personality` (`KismetMathLibrary.RandomInteger` 4))\n  (set `self.NpcRole` 0)",
        1,
    )
write("/Game/Pedestrians/BP_Pedestrian", ped)

route = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.0))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind hero (`GameplayStatics.GetPlayerPawn` 0))
  (bind cam (`GameplayStatics.GetPlayerCameraManager` 0))
  (if (< (`GameplayStatics.GetTimeSeconds`) 0.35)
    (`self.SetActorTickInterval` (`KismetMathLibrary.RandomFloatInRange` 0.67 0.98)))
  (if (and (`KismetSystemLibrary.IsValid` hero) (`KismetSystemLibrary.IsValid` cam))
    (bind eye (`PlayerCameraManager.GetCameraLocation` cam))
    (bind facing (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` cam)))
    (bind point (`self.K2_GetActorLocation`))
    (bind dist (`self.GetDistanceTo` hero))
    (if (`KismetSystemLibrary.IsValid` (`self.Resident`))
      (if (and (> (`Actor.GetDistanceTo` (`self.Resident`) hero) (`self.CullRange`)) (not (`Actor.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` facing (`KismetMathLibrary.GetDirectionUnitVector` eye (`Actor.K2_GetActorLocation` (`self.Resident`)))) 0.15))
        (`Actor.K2_DestroyActor` (`self.Resident`))
        (set `self.Resident` null))
      (elif (< dist (`self.SpawnRange`))
        (bind guess (`KismetMathLibrary.VLerp` point (`self.RouteEnd`) (`KismetMathLibrary.RandomFloat`)))
        (bind (_projected _navok) (`NavigationSystemV1.K2_ProjectPointToNavigation` guess null null (250.0 250.0 400.0)))
        (if _navok
          (bind spawnDist (`KismetMathLibrary.Vector_Distance` _projected (`Actor.K2_GetActorLocation` hero)))
          (bind viewDot (`KismetMathLibrary.Dot_VectorVector` facing (`KismetMathLibrary.GetDirectionUnitVector` eye _projected)))
          (if (and (> spawnDist (`self.MinSpawnDistance`)) (or (> spawnDist (`self.ViewSpawnDistance`)) (< viewDot 0.12)))
            (bind walker (`|SpawnActorFromClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C" (`KismetMathLibrary.MakeTransform` (+ _projected (0.0 0.0 92.0)) (`self.K2_GetActorRotation`)) "DontSpawnIfColliding" "MultiplyWithRoot" self null))
            (if (`KismetSystemLibrary.IsValid` walker)
              (set `self.Resident` walker)
              (set `/Game/Pedestrians/BP_Pedestrian.StartPoint` walker point)
              (set `/Game/Pedestrians/BP_Pedestrian.EndPoint` walker (`self.RouteEnd`))
              (set `/Game/Pedestrians/BP_Pedestrian.Crossing` walker (`self.Crossing`)))))))))

(fn `UserConstructionScript`)
'''
write("/Game/Pedestrians/BP_WalkRoute", route)

pop = read("/Game/Pedestrians/BP_Population")
pop2 = pop.replace("(set `self.NextScan` 270.0)", "(set `self.NextScan` (`self.PromptRange`))")
pop2 = pop2.replace("> (`self.GetDistanceTo` _asbp_pedestrian (`GameplayStatics.GetPlayerPawn` 0)) 395.0)", "> (`self.GetDistanceTo` _asbp_pedestrian (`GameplayStatics.GetPlayerPawn` 0)) (`self.TalkLeaveRange`))")
pop2 = pop2.replace("(set `self.TalkEnd` (+ (`GameplayStatics.GetTimeSeconds`) 4.25))", "(set `self.TalkEnd` (+ (`GameplayStatics.GetTimeSeconds`) (`self.TalkDuration`)))")
if pop2 == pop or "PromptRange" not in pop2 or "TalkDuration" not in pop2 or "TalkLeaveRange" not in pop2:
    raise RuntimeError("Population substitution failed")
write("/Game/Pedestrians/BP_Population", pop2)

ped_cdo = u.get_default_object(a.load_blueprint_class("/Game/Pedestrians/BP_Pedestrian"))
ped_cdo.modify()
mesh = ped_cdo.get_editor_property("mesh")
mesh.set_editor_property("visibility_based_anim_tick_option", u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
try:
    mesh.set_editor_property("enable_update_rate_optimizations", False)
except Exception as exc:
    log("URO skip " + repr(exc))
move = ped_cdo.get_editor_property("character_movement")
move.set_editor_property("use_rvo_avoidance", True)
assert a.save_loaded_asset(a.load_asset("/Game/Pedestrians/BP_Pedestrian"), False)

for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_WalkRoute",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Vehicles/BP_VegasMode",
    "/Game/Vehicles/BP_DriveHUD",
    "/Game/Vehicles/BP_Silverline",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
]:
    b.compile_blueprint(a.load_asset(path))
    log("compiled " + path)

log("done")
