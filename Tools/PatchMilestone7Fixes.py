"""Fix civilian panic priority, FX lifetime, combat idle retrigger, and test-area placement."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M7FX2 " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7fix.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def add_float(path, name):
    bp = a.load_asset(path)
    existing = [str(x).split(".")[-1] for x in b.list_member_variable_names(bp)]
    if name in existing:
        log("have " + name)
        return
    typed = b.get_basic_type_by_name("float")
    b.add_member_variable(bp, name, typed)
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    log("added " + name)


# Pedestrian panic priority and conversation interrupt
ped = read("/Game/Pedestrians/BP_Pedestrian")
old_talk = '''      (if (`self.Talking`)
        (`Controller.StopMovement` _asaicontroller)
        (`self.K2_SetActorRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` _returnvalue_2 _returnvalue_5))))
        (set `self.Arrived` true)
        (set `self.PauseUntil` (+ _returnvalue 0.85))
        (elif (>= _returnvalue (`self.ReactUntil`))'''
new_talk = '''      (bind _combatdir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
      (if (and (`KismetSystemLibrary.IsValid` _combatdir) (> (`/Game/Combat/BP_CombatDirector.DangerUntil` _combatdir) _returnvalue) (< (`KismetMathLibrary.Vector_Distance` _returnvalue_2 (`/Game/Combat/BP_CombatDirector.DangerPoint` _combatdir)) (`/Game/Combat/BP_CombatDirector.DangerRadius` _combatdir)))
        (if (<= (`self.PanicDelay`) 0.0)
          (set `self.PanicDelay` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.12 0.85))))
        (if (>= _returnvalue (`self.PanicDelay`))
          (set `self.Talking` false)
          (set `self.DangerPoint` (`/Game/Combat/BP_CombatDirector.DangerPoint` _combatdir))
          (set `self.ReactionCode` (`KismetMathLibrary.SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _combatdir) 1)) (> (`/Game/Combat/BP_CombatDirector.DangerKind` _combatdir) 0)))
          (set `self.CombatHold` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 3.2 5.4)))
          (set `self.ReactUntil` 0.0)))
      (if (and _returnvalue_8 (< _returnvalue_4 720.0))
        (bind _as_threat (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` (`GameplayStatics.GetPlayerCharacter` 0)))
        (if (and (`KismetSystemLibrary.IsValid` _as_threat) (> (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _as_threat) 0) (not (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Holstered` _as_threat)) (or (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Aiming` _as_threat) (< _returnvalue_4 280.0)))
          (set `self.Talking` false)
          (set `self.DangerPoint` _returnvalue_5)
          (set `self.ReactionCode` 7)
          (set `self.CombatHold` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 2.4 4.2)))
          (set `self.ReactUntil` 0.0)))
      (if (`self.Talking`)
        (`Controller.StopMovement` _asaicontroller)
        (`self.K2_SetActorRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` _returnvalue_2 _returnvalue_5))))
        (set `self.Arrived` true)
        (set `self.PauseUntil` (+ _returnvalue 0.85))
        (elif (>= _returnvalue (`self.ReactUntil`))'''
if old_talk not in ped:
    raise RuntimeError("pedestrian talking insert missing")
if "_combatdir" not in ped:
    ped = ped.replace(old_talk, new_talk, 1)
ped = ped.replace("(if (== (`self.ReactionCode`) 0)\n            (bind _returnvalue_11 (`GameplayStatics.GetActorOfClass` \"/Game/Combat/BP_CombatDirector.BP_CombatDirector_C\"))",
                  "(if (<= (`self.ReactionCode`) 1)\n            (bind _returnvalue_11 (`GameplayStatics.GetActorOfClass` \"/Game/Combat/BP_CombatDirector.BP_CombatDirector_C\"))",
                  1)
old_reset = '''          (set `self.ReactionCode` 0)
          (if (<= (`self.ImpactUntil`) _returnvalue)
            (set `self.DangerPoint` (0.0 0.0 0.0)))'''
new_reset = '''          (set `self.ReactionCode` 0)
          (if (<= (`self.ImpactUntil`) _returnvalue)
            (set `self.DangerPoint` (0.0 0.0 0.0)))
          (if (and (> (`self.CombatHold`) _returnvalue) (> (`self.ReactionCode`) -1))
            (set `self.ReactionCode` 5))'''
if old_reset in ped and "(> (`self.CombatHold`) _returnvalue)" not in ped:
    ped = ped.replace(old_reset, new_reset, 1)
if "(set `self.Talking` false)\n    (set `self.HitUntil`" not in ped:
    ped = ped.replace(
        "(set `self.HitUntil` (+ _returnvalue 0.4))",
        "(set `self.Talking` false)\n    (set `self.HitUntil` (+ _returnvalue 0.4))",
        1,
    )
ped = ped.replace(
    "(`KismetMathLibrary.FMax` (- (`self.Health`) Amount))",
    "(`KismetMathLibrary.FMax` (- (`self.Health`) Amount) 0.0)",
)
write("/Game/Pedestrians/BP_Pedestrian", ped)

# Combat FX lifetime
fx = read("/Game/Combat/BP_CombatFX")
fx = fx.replace("(set `self.LifeLeft` 0.18)", "(set `self.LifeLeft` 0.45)")
write("/Game/Combat/BP_CombatFX", fx)

# Character combat idle throttle and health clamp
add_float("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "CombatIdleUntil")
char = read("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
old_idle = '''      (if (and (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _returnvalue 1.4)) (not (`self.Reloading`)))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))'''
new_idle = '''      (if (and (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _returnvalue 1.4)) (not (`self.Reloading`)) (>= _returnvalue (`self.CombatIdleUntil`)))
        (set `self.CombatIdleUntil` (+ _returnvalue 1.15))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))'''
if old_idle not in char:
    raise RuntimeError("combat idle insert missing")
char = char.replace(old_idle, new_idle, 1)
char = char.replace(
    "(`KismetMathLibrary.FMax` (- (`self.Health`)",
    "(`KismetMathLibrary.FMax` (- (`self.Health`)",
)
write("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", char)

hostile = read("/Game/Combat/BP_HostileNPC")
hostile = hostile.replace(
    "(`KismetMathLibrary.FMax` (- (`self.Health`) Amount))",
    "(`KismetMathLibrary.FMax` (- (`self.Health`) Amount) 0.0)",
)
write("/Game/Combat/BP_HostileNPC", hostile)

# Move the combat test area beside the east avenue so traffic can react.
city = read("/Game/Pedestrians/BP_CityMode")
city = city.replace("(9050.0 5450.0 111.0)", "(11840.0 1860.0 111.0)")
city = city.replace("(9550.0 5750.0 111.0)", "(11910.0 2140.0 111.0)")
city = city.replace("(9150.0 6050.0 111.0)", "(11770.0 2420.0 111.0)")
write("/Game/Pedestrians/BP_CityMode", city)

area = read("/Game/Combat/BP_CombatTestArea")
area = area.replace("(9050.0 5450.0 111.0)", "(11840.0 1860.0 111.0)")
area = area.replace("(9550.0 5750.0 111.0)", "(11910.0 2140.0 111.0)")
area = area.replace("(9150.0 6050.0 111.0)", "(11770.0 2420.0 111.0)")
write("/Game/Combat/BP_CombatTestArea", area)
area_cls = a.load_blueprint_class("/Game/Combat/BP_CombatTestArea")
area_cdo = u.get_default_object(area_cls)
area_cdo.modify()
area_cdo.set_editor_property("spawn_a", u.Vector(11840.0, 1860.0, 111.0))
area_cdo.set_editor_property("spawn_b", u.Vector(11910.0, 2140.0, 111.0))
area_cdo.set_editor_property("spawn_c", u.Vector(11770.0, 2420.0, 111.0))
a.save_loaded_asset(a.load_asset("/Game/Combat/BP_CombatTestArea"), False)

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
log("danger before talk=" + str("_combatdir" in ped) + " code1 override=" + str("(<= (`self.ReactionCode`) 1)" in ped))
log("fx life=" + str("0.45" in read("/Game/Combat/BP_CombatFX")))
log("idle throttle=" + str("CombatIdleUntil" in read("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")))
log("done")
