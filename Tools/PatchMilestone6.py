"""Fix Milestone 6 pedestrian reactions, traffic cull, and horn distance."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M6P " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_m6p.txt")).write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    assert a.save_loaded_asset(bp, False)
    log("wrote " + path + " " + str(len(canonical)) + " compile=" + str(status))
    return canonical


ped = read("/Game/Pedestrians/BP_Pedestrian")
old_end = """              (elif (and _returnvalue_8 (< _returnvalue_4 118.0))
                (set `self.ReactionCode` 1)))))
        (if (> (`self.ReactionCode`) 0)"""
new_end = """              (elif (and _returnvalue_8 (< _returnvalue_4 118.0))
                (set `self.ReactionCode` 1)))))
        (if (== (`self.ReactionCode`) 0)
          (bind cars (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
          (for car cars
            (bind _asbp_traffic_car (cast `/Game/Traffic/BP_TrafficCar` car))
            (bind carDist (`self.GetDistanceTo` _asbp_traffic_car))
            (bind carSpeed (`KismetMathLibrary.VSize` (`self.GetVelocity` _asbp_traffic_car)))
            (if (and (> (`/Game/Traffic/BP_TrafficCar.ImpactUntil` _asbp_traffic_car) _returnvalue) (< carDist 1750.0))
              (set `self.ReactionCode` 4)
              (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car))
              (elif (and (< carDist 1660.0) (> carSpeed 235.0) (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` (`self.GetVelocity` _asbp_traffic_car)) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation` _asbp_traffic_car) _returnvalue_2)) 0.72))
                (set `self.ReactionCode` 3)
                (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car))
                (elif (and (< carDist 1550.0) (> (`/Game/Traffic/BP_TrafficCar.LastHorn` _asbp_traffic_car) _returnvalue))
                  (set `self.ReactionCode` 2)
                  (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car)))))))
        (if (> (`self.ReactionCode`) 0)"""
if old_end not in ped:
    raise RuntimeError("pedestrian reaction block not found")
ped = ped.replace(old_end, new_end, 1)

old_dir = "(`KismetMathLibrary.GetDirectionUnitVector` (`KismetMathLibrary.SelectVector` (`self.DangerPoint`) _returnvalue_5 (> (`self.ImpactUntil`) _returnvalue)) _returnvalue_2)"
new_dir = "(`KismetMathLibrary.GetDirectionUnitVector` (`KismetMathLibrary.SelectVector` (`self.DangerPoint`) _returnvalue_5 (or (> (`self.ImpactUntil`) _returnvalue) (> (`KismetMathLibrary.VSize` (`self.DangerPoint`)) 1.0))) _returnvalue_2)"
if old_dir not in ped:
    raise RuntimeError("pedestrian threat direction not found")
ped = ped.replace(old_dir, new_dir, 1)

old_clear = """      (elif (>= _returnvalue (`self.ReactUntil`))
        (set `self.ReactionCode` 0)"""
new_clear = """      (elif (>= _returnvalue (`self.ReactUntil`))
        (set `self.ReactionCode` 0)
        (if (<= (`self.ImpactUntil`) _returnvalue)
          (set `self.DangerPoint` (0.0 0.0 0.0)))"""
if old_clear not in ped:
    raise RuntimeError("pedestrian reaction clear not found")
ped = ped.replace(old_clear, new_clear, 1)

old_tail = """    (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    (for _array_element _outactors
      (bind _asbp_traffic_car (cast `/Game/Traffic/BP_TrafficCar` _array_element))
      (bind _returnvalue_12 (`self.GetDistanceTo` _asbp_traffic_car))
      (bind _returnvalue_13 (`KismetMathLibrary.VSize` (`self.GetVelocity` _asbp_traffic_car)))
      (if (and (> (`/Game/Traffic/BP_TrafficCar.ImpactUntil` _asbp_traffic_car) _returnvalue) (< _returnvalue_12 1750.0))
        (set `self.ReactionCode` 4)
        (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car))
        (elif (and (< _returnvalue_12 1660.0) (> _returnvalue_13 235.0) (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` (`self.GetVelocity` _asbp_traffic_car)) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation` _asbp_traffic_car) _returnvalue_2)) 0.72))
          (set `self.ReactionCode` 3)
          (elif (and (< _returnvalue_12 1550.0) (> (`/Game/Traffic/BP_TrafficCar.LastHorn` _asbp_traffic_car) _returnvalue))
            (set `self.ReactionCode` 2))))
      (if (> (`self.ReactionCode`) 0)
        (set `self.ReactUntil` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 1.35 2.45)))
        (set `self.Arrived` true)
        (set `self.PauseUntil` (+ (`self.ReactUntil`) 0.35))))
    (set `self.LastSpeed` _returnvalue_7)))"""
# The live dump used _returnvalue_12 without a separate speed bind. Match the saved graph.
old_tail_live = """    (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    (for _array_element _outactors
      (bind _asbp_traffic_car (cast `/Game/Traffic/BP_TrafficCar` _array_element))
      (bind _returnvalue_12 (`self.GetDistanceTo` _asbp_traffic_car))
      (if (and (> (`/Game/Traffic/BP_TrafficCar.ImpactUntil` _asbp_traffic_car) _returnvalue) (< _returnvalue_12 1750.0))
        (set `self.ReactionCode` 4)
        (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car))
        (elif (and (< _returnvalue_12 1660.0) (> (`KismetMathLibrary.VSize` (`self.GetVelocity` _asbp_traffic_car)) 235.0) (> (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.Normal` (`self.GetVelocity` _asbp_traffic_car)) (`KismetMathLibrary.GetDirectionUnitVector` (`self.K2_GetActorLocation` _asbp_traffic_car) _returnvalue_2)) 0.72))
          (set `self.ReactionCode` 3)
          (elif (and (< _returnvalue_12 1550.0) (> (`/Game/Traffic/BP_TrafficCar.LastHorn` _asbp_traffic_car) _returnvalue))
            (set `self.ReactionCode` 2))))
      (if (> (`self.ReactionCode`) 0)
        (set `self.ReactUntil` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 1.35 2.45)))
        (set `self.Arrived` true)
        (set `self.PauseUntil` (+ (`self.ReactUntil`) 0.35))))
    (set `self.LastSpeed` _returnvalue_7)))"""
if old_tail_live in ped:
    ped = ped.replace(old_tail_live, "    (set `self.LastSpeed` _returnvalue_7)))", 1)
elif old_tail in ped:
    ped = ped.replace(old_tail, "    (set `self.LastSpeed` _returnvalue_7)))", 1)
else:
    raise RuntimeError("pedestrian traffic tail not found")

write("/Game/Pedestrians/BP_Pedestrian", ped)

mgr = read("/Game/Traffic/BP_TrafficManager")
old_cull = """    (if (and (`KismetSystemLibrary.IsValid` _returnvalue) (> (`self.GetDistanceTo` _returnvalue _array_element) (`self.CullRange`)) (not (`self.WasRecentlyRendered` _array_element 1.2)))
      (`self.K2_DestroyActor` _array_element)
      (set `self.ActiveCount` (- (`self.ActiveCount`) 1)))"""
new_cull = """    (if (and (`KismetSystemLibrary.IsValid` _returnvalue) (> (`KismetMathLibrary.Vector_Distance` (`self.K2_GetActorLocation` _array_element) (`self.K2_GetActorLocation` _returnvalue)) (`self.CullRange`)) (not (`Actor.WasRecentlyRendered` _array_element 1.2)))
      (`self.K2_DestroyActor` _array_element)
      (set `self.ActiveCount` (- (`self.ActiveCount`) 1)))"""
if old_cull not in mgr:
    raise RuntimeError("manager cull block not found")
mgr = mgr.replace(old_cull, new_cull, 1)

old_horn = "(if (< (`self.GetDistanceTo` _asbp_traffic_car (`GameplayStatics.GetPlayerPawn` 0)) 1800.0)"
new_horn = "(if (< (`Actor.GetDistanceTo` _asbp_traffic_car (`GameplayStatics.GetPlayerPawn` 0)) 1800.0)"
if old_horn not in mgr:
    raise RuntimeError("manager horn distance not found")
mgr = mgr.replace(old_horn, new_horn, 1)
write("/Game/Traffic/BP_TrafficManager", mgr)

for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/Vehicles/BP_Silverline",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
]:
    status = b.compile_blueprint(a.load_asset(path))
    log("compiled " + path + " " + str(status))

log("done")
