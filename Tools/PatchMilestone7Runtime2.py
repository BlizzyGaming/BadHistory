"""Keep combat FX visible, clamp health, and stop vehicle reactions from cancelling panic."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M7R2 " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7r2.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


fx = read("/Game/Combat/BP_CombatFX")
fx = fx.replace("(set `self.LifeLeft` 0.45)", "(set `self.LifeLeft` 2.0)")
fx = fx.replace("(0.08 0.08 0.08)", "(0.16 0.16 0.16)")
write("/Game/Combat/BP_CombatFX", fx)
fx_cls = a.load_blueprint_class("/Game/Combat/BP_CombatFX")
fx_cdo = u.get_default_object(fx_cls)
fx_cdo.modify()
fx_cdo.set_editor_property("life_left", 2.0)
a.save_loaded_asset(a.load_asset("/Game/Combat/BP_CombatFX"), False)
log("fx default=" + str(fx_cdo.get_editor_property("life_left")))

for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_HostileNPC",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
]:
    dsl = read(path)
    old = "(`KismetMathLibrary.FMax` (- (`self.Health`) Amount))"
    new = "(`KismetMathLibrary.FMax` (- (`self.Health`) Amount) 0.0)"
    if old in dsl:
        dsl = dsl.replace(old, new)
        write(path, dsl)
    else:
        log("fmax marker missing " + path)

ped = read("/Game/Pedestrians/BP_Pedestrian")
old_reset = '''        (elif (>= _returnvalue (`self.ReactUntil`))
          (set `self.ReactionCode` 0)
          (if (<= (`self.ImpactUntil`) _returnvalue)
            (set `self.DangerPoint` (0.0 0.0 0.0)))
          (if (and (> (`self.CombatHold`) _returnvalue) (> (`self.ReactionCode`) -1))
            (set `self.ReactionCode` 5))'''
new_reset = '''        (elif (>= _returnvalue (`self.ReactUntil`))
          (if (<= (`self.CombatHold`) _returnvalue)
            (set `self.ReactionCode` 0)
            (set `self.PanicDelay` 0.0)
            (if (<= (`self.ImpactUntil`) _returnvalue)
              (set `self.DangerPoint` (0.0 0.0 0.0))))
          (if (and (> (`self.CombatHold`) _returnvalue) (<= (`self.ReactionCode`) 1))
            (set `self.ReactionCode` 5))'''
if old_reset not in ped:
    (out / "M7_Pedestrian_reset_missing.txt").write_text(ped, encoding="utf8")
    raise RuntimeError("pedestrian reset marker missing")
ped = ped.replace(old_reset, new_reset, 1)
old_vehicle = '''            (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
            (for _array_element _outactors
              (bind _asbp_traffic_car (cast `/Game/Traffic/BP_TrafficCar` _array_element))
              (bind _returnvalue_13 (`self.GetDistanceTo` _asbp_traffic_car))
              (if (and (> (`/Game/Traffic/BP_TrafficCar.ImpactUntil` _asbp_traffic_car) _returnvalue) (< _returnvalue_13 1750.0))
                (set `self.ReactionCode` 4)'''
new_vehicle = '''            (if (<= (`self.ReactionCode`) 4)
              (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
              (for _array_element _outactors
                (bind _asbp_traffic_car (cast `/Game/Traffic/BP_TrafficCar` _array_element))
                (bind _returnvalue_13 (`self.GetDistanceTo` _asbp_traffic_car))
                (if (and (> (`/Game/Traffic/BP_TrafficCar.ImpactUntil` _asbp_traffic_car) _returnvalue) (< _returnvalue_13 1750.0))
                  (set `self.ReactionCode` 4)'''
if old_vehicle not in ped:
    (out / "M7_Pedestrian_vehicle_missing.txt").write_text(ped, encoding="utf8")
    raise RuntimeError("pedestrian vehicle marker missing")
ped = ped.replace(old_vehicle, new_vehicle, 1)
# Close the extra vehicle if after the horn branch.
old_horn_end = '''                    (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car)))))))
          (if (> (`self.ReactionCode`) 0)'''
new_horn_end = '''                    (set `self.DangerPoint` (`self.K2_GetActorLocation` _asbp_traffic_car))))))))
          (if (> (`self.ReactionCode`) 0)'''
if old_horn_end not in ped:
    (out / "M7_Pedestrian_horn_missing.txt").write_text(ped, encoding="utf8")
    raise RuntimeError("pedestrian horn close marker missing")
ped = ped.replace(old_horn_end, new_horn_end, 1)
write("/Game/Pedestrians/BP_Pedestrian", ped)

for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Combat/BP_CombatFX",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatTestArea",
    "/Game/Combat/BP_Weapon",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController",
    "/Game/Vehicles/BP_Silverline",
]:
    bp = a.load_asset(path)
    log("compile " + path.split("/")[-1] + "=" + str(b.compile_blueprint(bp)))

ped = read("/Game/Pedestrians/BP_Pedestrian")
log("combat hold keep=" + str("(<= (`self.CombatHold`) _returnvalue)" in ped))
log("vehicle gated=" + str("(<= (`self.ReactionCode`) 4)" in ped))
log("fx life=" + str("2.0" in read("/Game/Combat/BP_CombatFX")))
log("done")
