"""Fix shotgun/rifle grip sockets, pellet damage gating, rifle range, and blood presentation."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7RF " + str(msg))


def write_bp(path, dsl, tag):
    (out / (path.split("/")[-1] + "_" + tag + "_src.txt")).write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_" + tag + ".txt")).write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log(path + " compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def read_bp(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


# Socket-aligned long-gun grips. Yaw 90 turns mesh -X into parent +Y, so the
# previous GripX values left the shotgun and rifle sitting behind the hand.
char_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
char = read_bp(char_path)
old_shot = '''        (set `self.GripX` 36.0)
        (set `self.GripY` 1.4)
        (set `self.GripZ` 0.8)'''
new_shot = '''        (set `self.GripX` 0.0)
        (set `self.GripY` 38.0)
        (set `self.GripZ` 1.2)'''
old_rifle = '''        (set `self.GripX` 18.5)
        (set `self.GripY` 1.2)
        (set `self.GripZ` 1.2)'''
new_rifle = '''        (set `self.GripX` 0.4)
        (set `self.GripY` 18.0)
        (set `self.GripZ` 2.4)'''
if old_shot not in char:
    raise RuntimeError("shotgun grip marker missing")
if old_rifle not in char:
    raise RuntimeError("rifle grip marker missing")
char = char.replace(old_shot, new_shot, 1).replace(old_rifle, new_rifle, 1)
char = char.replace(
    "(if (and (not (`self.bDead`)) (> Amount 0.0) (> (- _returnvalue (`self.LastDamageTime`)) 0.08))",
    "(if (and (not (`self.bDead`)) (> Amount 0.0) (or (== DamageKind 2) (> (- _returnvalue (`self.LastDamageTime`)) 0.08)))",
    1,
)
old_death = '''      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 34.0 34.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 16.0))))'''
new_death = '''      (bind _blooddir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
      (if (or (not (`KismetStringLibrary.Contains` (`KismetSystemLibrary.GetObjectName` _blooddir) "BP_CombatDirector" true)) (> (`/Game/Combat/BP_CombatDirector.BloodLevel` _blooddir) 0))
        (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 34.0 34.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 16.0)))))'''
if old_death not in char:
    raise RuntimeError("player death blood marker missing")
char = char.replace(old_death, new_death, 1)
write_bp(char_path, char, "m7rf")

for path, old, new, tag in [
    (
        "/Game/Pedestrians/BP_Pedestrian",
        "(if (and (not (`self.bDead`)) (> Amount 0.0) (> (- _returnvalue (`self.LastDamageTime`)) 0.08))",
        "(if (and (not (`self.bDead`)) (> Amount 0.0) (or (== DamageKind 2) (> (- _returnvalue (`self.LastDamageTime`)) 0.08)))",
        "m7rf",
    ),
    (
        "/Game/Combat/BP_HostileNPC",
        "(if (and (not (`self.bDead`)) (> Amount 0.0) (> (- _returnvalue (`self.LastDamageTime`)) 0.08))",
        "(if (and (not (`self.bDead`)) (> Amount 0.0) (or (== DamageKind 2) (> (- _returnvalue (`self.LastDamageTime`)) 0.08)))",
        "m7rf",
    ),
]:
    dsl = read_bp(path)
    if old not in dsl:
        raise RuntimeError("damage gate missing " + path)
    dsl = dsl.replace(old, new, 1)
    if path.endswith("BP_Pedestrian"):
        old_d = '''      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 32.0 32.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 18.0)'''
        new_d = '''      (bind _blooddir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
      (if (or (not (`KismetStringLibrary.Contains` (`KismetSystemLibrary.GetObjectName` _blooddir) "BP_CombatDirector" true)) (> (`/Game/Combat/BP_CombatDirector.BloodLevel` _blooddir) 0))
        (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 32.0 32.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 18.0))'''
    else:
        old_d = '''      (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 36.0 36.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 18.0)'''
        new_d = '''      (bind _blooddir (`GameplayStatics.GetActorOfClass` "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
      (if (or (not (`KismetStringLibrary.Contains` (`KismetSystemLibrary.GetObjectName` _blooddir) "BP_CombatDirector" true)) (> (`/Game/Combat/BP_CombatDirector.BloodLevel` _blooddir) 0))
        (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (12.0 36.0 36.0) (+ (`self.K2_GetActorLocation`) (0.0 0.0 -86.0)) (`KismetMathLibrary.MakeRotator` 0.0) 18.0))'''
    if old_d not in dsl:
        raise RuntimeError("death blood marker missing " + path)
    dsl = dsl.replace(old_d, new_d, 1)
    write_bp(path, dsl, tag)

# Rifle range is 7000. CombatShot camera-end math is hoisted and uses the CDO range.
shot_bp = a.load_asset("/Game/Combat/BP_CombatShot")
shot_cdo = u.get_default_object(shot_bp.generated_class())
shot_cdo.set_editor_property("shot_range", 7000.0)
shot_cdo.set_editor_property("shot_damage", 18.0)
shot_cdo.set_editor_property("life_left", 0.12)
a.save_loaded_asset(shot_bp, False)
log("cdo range=" + str(shot_cdo.get_editor_property("shot_range")))

shot = read_bp("/Game/Combat/BP_CombatShot")
if "ShotDamage" in shot and "(set `self.ShotDamage` 0.0)" not in shot:
    shot = shot.replace(
        "(`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian (`self.ShotDamage`) 2)",
        "(`/Game/Pedestrians/BP_Pedestrian.ApplyCombatDamage` _asbp_pedestrian (`self.ShotDamage`) 2)\n      (set `self.ShotDamage` 0.0)",
        1,
    )
    shot = shot.replace(
        "(`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc (`self.ShotDamage`) 2)",
        "(`/Game/Combat/BP_HostileNPC.ApplyCombatDamage` _asbp_hostile_npc (`self.ShotDamage`) 2)\n    (set `self.ShotDamage` 0.0)",
        1,
    )
    shot = shot.replace(
        "(`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _asbp_third_person_character_2 (`self.ShotDamage`) 2)",
        "(`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.ApplyCombatDamage` _asbp_third_person_character_2 (`self.ShotDamage`) 2)\n        (set `self.ShotDamage` 0.0)",
        1,
    )
    write_bp("/Game/Combat/BP_CombatShot", shot, "m7rf")

fx = read_bp("/Game/Combat/BP_CombatFX")
old_fx = '''    (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (6.0 10.0 10.0) (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) 12.0)'''
new_fx = '''    (`GameplayStatics.SpawnDecalAtLocation` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (6.0 10.0 10.0) (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) 12.0)
    (if (`KismetStringLibrary.Contains` _returnvalue "BP_Pedestrian" true)
      (bind _aswoundped (cast `/Game/Pedestrians/BP_Pedestrian` (`self.GetOwner`)))
      (`GameplayStatics.SpawnDecalAttached` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (5.0 8.0 8.0) (`/Game/Pedestrians/BP_Pedestrian.Mesh` _aswoundped) "None" (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) "KeepWorldPosition" 14.0)
      (elif (`KismetStringLibrary.Contains` _returnvalue "BP_HostileNPC" true)
        (bind _aswoundhost (cast `/Game/Combat/BP_HostileNPC` (`self.GetOwner`)))
        (`GameplayStatics.SpawnDecalAttached` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (5.0 8.0 8.0) (`/Game/Combat/BP_HostileNPC.Mesh` _aswoundhost) "None" (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) "KeepWorldPosition" 14.0)
        (elif (`KismetStringLibrary.Contains` _returnvalue "BP_ThirdPersonCharacter" true)
          (bind _aswoundchar (cast `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` (`self.GetOwner`)))
          (`GameplayStatics.SpawnDecalAttached` "/Game/Combat/FX/M_DecalBlood.M_DecalBlood" (5.0 8.0 8.0) (`/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.Mesh` _aswoundchar) "None" (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) "KeepWorldPosition" 14.0))))'''
if old_fx not in fx:
    raise RuntimeError("combatfx blood marker missing")
fx = fx.replace(old_fx, new_fx, 1)
try:
    write_bp("/Game/Combat/BP_CombatFX", fx, "m7rf")
except Exception as exc:
    log("combatfx attached decal failed " + repr(exc))
    write_bp("/Game/Combat/BP_CombatFX", read_bp("/Game/Combat/BP_CombatFX"), "m7rf_restore")

for wpath, gx, gy, gz in [
    ("/Game/Combat/BP_Weapon_Shotgun", 0.0, 38.0, 1.2),
    ("/Game/Combat/BP_Weapon_Rifle", 0.4, 18.0, 2.4),
]:
    bp = a.load_asset(wpath)
    cdo = u.get_default_object(bp.generated_class())
    for name, value in (("grip_x", gx), ("grip_y", gy), ("grip_z", gz), ("grip_yaw", 90.0)):
        try:
            cdo.set_editor_property(name, value)
        except Exception as exc:
            log(wpath + " " + name + " fail " + repr(exc))
    a.save_loaded_asset(bp, False)
    log("cdo " + wpath.split("/")[-1])

log("done")
