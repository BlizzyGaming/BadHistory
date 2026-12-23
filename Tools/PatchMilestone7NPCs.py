"""Add civilian panic, conversation interrupt, traffic combat reactions, and vehicle damage."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M7N " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7n.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)


ped = read("/Game/Pedestrians/BP_Pedestrian")
if "BP_CombatDirector" not in ped:
    old = '''  (bind _asaicontroller (cast `AIController` (`self.GetController`)))
  (if (`KismetSystemLibrary.IsValid` _returnvalue_3)'''
    new = '''  (bind _asaicontroller (cast `AIController` (`self.GetController`)))
  (if (`self.bDead`)
    (`Controller.StopMovement` _asaicontroller)
    (elif (`KismetSystemLibrary.IsValid` _returnvalue_3)'''
    if old not in ped:
        raise RuntimeError("pedestrian tick insert point missing")
    ped = ped.replace(old, new, 1)
    old2 = '''        (if (== (`self.ReactionCode`) 0)
          (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))'''
    new2 = '''        (if (== (`self.ReactionCode`) 0)
          (bind _director (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
          (if (`KismetSystemLibrary.IsValid` _director)
            (if (and (> (`/Game/Combat/BP_CombatDirector.DangerUntil` _director) _returnvalue) (< (`KismetMathLibrary.Vector_Distance` _returnvalue_2 (`/Game/Combat/BP_CombatDirector.DangerPoint` _director)) (`/Game/Combat/BP_CombatDirector.DangerRadius` _director)))
              (if (<= (`self.PanicDelay`) 0.0)
                (set `self.PanicDelay` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.12 0.85))))
              (if (>= _returnvalue (`self.PanicDelay`))
                (set `self.Talking` false)
                (set `self.DangerPoint` (`/Game/Combat/BP_CombatDirector.DangerPoint` _director))
                (set `self.ReactionCode` (`KismetMathLibrary.SelectInt` 7 (`KismetMathLibrary.SelectInt` 6 5 (> (`/Game/Combat/BP_CombatDirector.DangerKind` _director) 1)) (> (`/Game/Combat/BP_CombatDirector.DangerKind` _director) 0)))
                (set `self.CombatHold` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 3.2 5.4))))))
          (if (and (== (`self.ReactionCode`) 0) _returnvalue_8 (< _returnvalue_4 720.0))
            (bind _as_player (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` (`GameplayStatics.GetPlayerCharacter` 0)))
            (if (and (`KismetSystemLibrary.IsValid` _as_player) (> (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.WeaponSlot` _as_player) 0) (not (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Holstered` _as_player)) (or (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Aiming` _as_player) (< _returnvalue_4 280.0)))
              (set `self.Talking` false)
              (set `self.DangerPoint` _returnvalue_5)
              (set `self.ReactionCode` 7)
              (set `self.CombatHold` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 2.4 4.2)))))
          (bind _outactors (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))'''
    if old2 not in ped:
        raise RuntimeError("pedestrian reaction insert point missing")
    ped = ped.replace(old2, new2, 1)
    # close the extra elif opened at tick start: original ended with three closing parens after LastSpeed
    # original ending: (set LastSpeed)))  -- one for valid pawn, one for tick event
    # we added elif, so need one extra close before event end. The original last line is:
    #     (set `self.LastSpeed` _returnvalue_7)))
    ped = ped.replace(
        "    (set `self.LastSpeed` _returnvalue_7)))",
        "    (set `self.LastSpeed` _returnvalue_7))))",
        1,
    )
    write("/Game/Pedestrians/BP_Pedestrian", ped)
else:
    log("pedestrian already patched")

pop = read("/Game/Pedestrians/BP_Population")
if "bDead" not in pop:
    pop = pop.replace(
        "(if (or (> (`/Game/Pedestrians/BP_Pedestrian.ImpactUntil` _asbp_pedestrian) _returnvalue_2) (not (`KismetSystemLibrary.IsValid` _returnvalue)) (> _returnvalue_2 (`self.TalkEnd`)) (> (`self.GetDistanceTo` _asbp_pedestrian (`GameplayStatics.GetPlayerPawn` 0)) (`self.TalkLeaveRange`)))",
        "(if (or (`/Game/Pedestrians/BP_Pedestrian.bDead` _asbp_pedestrian) (> (`/Game/Pedestrians/BP_Pedestrian.ReactionCode` _asbp_pedestrian) 1) (> (`/Game/Pedestrians/BP_Pedestrian.ImpactUntil` _asbp_pedestrian) _returnvalue_2) (not (`KismetSystemLibrary.IsValid` _returnvalue)) (> _returnvalue_2 (`self.TalkEnd`)) (> (`self.GetDistanceTo` _asbp_pedestrian (`GameplayStatics.GetPlayerPawn` 0)) (`self.TalkLeaveRange`)))",
        1,
    )
    pop = pop.replace(
        "(if (and (< _returnvalue_3 (`self.NextScan`)) (<= (`/Game/Pedestrians/BP_Pedestrian.ReactionCode` _asbp_pedestrian_2) 1))",
        "(if (and (not (`/Game/Pedestrians/BP_Pedestrian.bDead` _asbp_pedestrian_2)) (< _returnvalue_3 (`self.NextScan`)) (<= (`/Game/Pedestrians/BP_Pedestrian.ReactionCode` _asbp_pedestrian_2) 1))",
        1,
    )
    # Dead pedestrians are already excluded from the talk candidate scan.
    # vehicle collision damage
    pop = pop.replace(
        '''      (if (< (`self.GetDistanceTo` _asbp_pedestrian SelfActor) 1750.0)
        (set `/Game/Pedestrians/BP_Pedestrian.DangerPoint` _asbp_pedestrian (`self.K2_GetActorLocation` SelfActor))
        (set `/Game/Pedestrians/BP_Pedestrian.ImpactUntil` _asbp_pedestrian (+ (`GameplayStatics.GetTimeSeconds`) 0.7))
        (set `/Game/Pedestrians/BP_Pedestrian.ReactUntil` _asbp_pedestrian 0.0)))))''',
        '''      (if (< (`self.GetDistanceTo` _asbp_pedestrian SelfActor) 1750.0)
        (set `/Game/Pedestrians/BP_Pedestrian.DangerPoint` _asbp_pedestrian (`self.K2_GetActorLocation` SelfActor))
        (set `/Game/Pedestrians/BP_Pedestrian.ImpactUntil` _asbp_pedestrian (+ (`GameplayStatics.GetTimeSeconds`) 0.7))
        (set `/Game/Pedestrians/BP_Pedestrian.ReactUntil` _asbp_pedestrian 0.0)
        (if (< (`self.GetDistanceTo` _asbp_pedestrian SelfActor) 220.0)
          (`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian (`KismetMathLibrary.SelectFloat` (`self.VehicleDamage`) 16.0 (> (`self.VehicleDamage`) 0.0)) 3))))))''',
        1,
    )
    write("/Game/Pedestrians/BP_Population", pop)
else:
    log("population already patched")

car = read("/Game/Traffic/BP_TrafficCar")
if "CombatReactUntil" not in car:
    old = '''        (if (< _returnvalue (`self.HornReactUntil`))
          (set `self.DesiredSpeed` (* (`self.DesiredSpeed`) 0.38)))'''
    new = '''        (if (< _returnvalue (`self.HornReactUntil`))
          (set `self.DesiredSpeed` (* (`self.DesiredSpeed`) 0.38)))
        (bind _director (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
        (if (`KismetSystemLibrary.IsValid` _director)
          (if (and (> (`/Game/Combat/BP_CombatDirector.DangerUntil` _director) _returnvalue) (< (`KismetMathLibrary.Vector_Distance` _returnvalue_2 (`/Game/Combat/BP_CombatDirector.DangerPoint` _director)) 2300.0) (>= _returnvalue (`self.CombatHold`)))
            (set `self.CombatHold` (+ _returnvalue (`KismetMathLibrary.RandomFloatInRange` 2.8 4.6)))
            (set `self.CombatReactUntil` (+ _returnvalue (`KismetMathLibrary.SelectFloat` 1.6 2.4 (== (`self.Personality`) 0))))
            (set `self.CombatReactMode` (`KismetMathLibrary.SelectInt` 2 1 (> (`self.Personality`) 1)))))
        (if (< _returnvalue (`self.CombatReactUntil`))
          (if (== (`self.CombatReactMode`) 1)
            (set `self.DesiredSpeed` 0.0)
            (else
              (set `self.DesiredSpeed` (`KismetMathLibrary.FMin` (* (`self.CruiseSpeed`) 1.18) 1500.0)))))
        (bind _flee (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
        (for _walker _flee
          (bind _as_walker (cast `/Game/Pedestrians/BP_Pedestrian` _walker))
          (if (and (> (`/Game/Pedestrians/BP_Pedestrian.ReactionCode` _as_walker) 4) (< (`self.GetDistanceTo` _as_walker) 780.0))
            (set `self.DesiredSpeed` 0.0)))'''
    if old not in car:
        raise RuntimeError("traffic insert point missing")
    car = car.replace(old, new, 1)
    write("/Game/Traffic/BP_TrafficCar", car)
else:
    log("traffic already patched")

# pedestrian begin play health
ped = read("/Game/Pedestrians/BP_Pedestrian")
if "(set `self.MaxHealth` 60.0)" not in ped:
    ped = ped.replace(
        "(set `self.NpcRole` 0)",
        "(set `self.NpcRole` 0)\n  (set `self.MaxHealth` 60.0)\n  (set `self.Health` 60.0)",
        1,
    )
    write("/Game/Pedestrians/BP_Pedestrian", ped)

log("npc patches done")
