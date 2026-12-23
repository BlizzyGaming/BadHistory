"""Repair movement authority, per-weapon holds, and NPC health/damage."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7CR " + str(msg))


def add_var(bp, name, typ, default):
    try:
        cdo = u.get_default_object(bp.generated_class())
        cdo.get_editor_property(name.lower() if name[0].isupper() else name)
        log("var exists " + name)
        return
    except Exception:
        pass
    added = False
    for candidate in (typ, typ.lower(), "float" if typ == "real" else typ):
        try:
            b.add_member_variable(bp, name, candidate)
            log("added " + name + " as " + candidate)
            added = True
            break
        except Exception as exc:
            log("add " + name + " " + candidate + " fail " + repr(exc)[:100])
    if not added:
        try:
            pin = u.EdGraphPinType()
            pin.set_editor_property("pin_category", "real" if typ in ("float", "real", "double") else typ)
            if typ in ("float", "real", "double"):
                try:
                    pin.set_editor_property("pin_sub_category", "double")
                except Exception:
                    pass
            b.add_member_variable(bp, name, pin)
            log("added pin " + name)
            added = True
        except Exception as exc:
            log("pin add " + name + " fail " + repr(exc)[:140])
    if not added:
        raise RuntimeError("could not add " + name)
    b.compile_blueprint(bp)
    try:
        cdo = u.get_default_object(bp.generated_class())
        cdo.set_editor_property(name, default)
        log("default " + name + "=" + str(cdo.get_editor_property(name)))
    except Exception as exc:
        log("default " + name + " fail " + repr(exc)[:120])


def write_bp(path, dsl, tag):
    (out / (path.split("/")[-1] + "_" + tag + "_src.txt")).write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    d.call_method("Write", (path, dsl, ""))
    canonical = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_" + tag + ".txt")).write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log(path + " compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


# --- Character variables and CDO walk speed ---
char_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
char_bp = a.load_asset(char_path)
cdo = u.get_default_object(char_bp.generated_class())
move = cdo.get_editor_property("character_movement")
move.set_editor_property("max_walk_speed", 300.0)
log("cdo max_walk_speed=" + str(move.get_editor_property("max_walk_speed")))
for prop, val in [("WalkSpeed", 300.0), ("RunSpeed", 600.0), ("AimWalkSpeed", 180.0), ("bRunning", False), ("HoldAnimState", 0)]:
    try:
        cdo.set_editor_property(prop, val)
        log("cdo " + prop + "=" + str(cdo.get_editor_property(prop)))
    except Exception as exc:
        log("cdo " + prop + " fail " + repr(exc)[:100])
b.compile_blueprint(char_bp)
a.save_loaded_asset(char_bp, False)

dsl = d.call_method("Read", (char_path, "", False)).get_editor_property("dsl") or ""
(out / "BP_ThirdPersonCharacter_m7cr_before.txt").write_text(dsl, encoding="utf8")

# BeginPlay: start at walk speed.
old_begin = """(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.0)
  (set `self.MaxHealth` 100.0)"""
new_begin = """(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.0)
  (set `self.WalkSpeed` 300.0)
  (set `self.RunSpeed` 600.0)
  (set `self.AimWalkSpeed` 180.0)
  (set `self.bRunning` false)
  (set `self.HoldAnimState` 0)
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 300.0)
  (set `self.MaxHealth` 100.0)"""
if old_begin not in dsl:
    raise RuntimeError("beginplay needle missing")
if "MaxWalkSpeed" not in dsl.split("(event `self.ReceiveBeginPlay`")[1][:800]:
    dsl = dsl.replace(old_begin, new_begin, 1)

# Per-weapon damage and full supporting-hand IK.
repls = [
    ("(set `self.WeaponDamage` 18.0)", "(set `self.WeaponDamage` 22.0)"),
    ("(set `self.WeaponDamage` 28.0)", "(set `self.WeaponDamage` 30.0)"),
    ("(set `self.WeaponDamage` 42.0)", "(set `self.WeaponDamage` 48.0)"),
    ("(set `self.LeftHandIK` 0.55)", "(set `self.LeftHandIK` 1.0)"),
]
for old, new in repls:
    if old not in dsl:
        log("missing replace " + old)
    dsl = dsl.replace(old, new)

# Authoritative movement and hold-state animation.
old_tick_move = """      (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not (`self.Aiming`)))
      (set `self.bUseControllerRotationYaw` (`self.Aiming`))
      (if (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)) (not (`self.Reloading`)) (not (`self.Equipping`)) (>= _returnvalue (`self.CombatHoldUntil`)))
        (set `self.CombatHoldUntil` (+ _returnvalue 0.28))
        (if (> (`self.WeaponSlot`) 2)
          (if (`self.Aiming`)
            (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
            (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 350.0)
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/Jog/MF_Rifle_Jog_Fwd.MF_Rifle_Jog_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
              (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 20.0)
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/Walk/MF_Rifle_Walk_Fwd.MF_Rifle_Walk_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
                (else
                  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)))))
          (elif (`self.Aiming`)
            (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
            (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 350.0)
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/Jog/MF_Pistol_Jog_Fwd.MF_Pistol_Jog_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
              (elif (> (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 20.0)
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/Walk/MF_Pistol_Walk_Fwd.MF_Pistol_Walk_Fwd" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)
                (else
                  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 6 0.0 0.0)))))))"""

new_tick_move = """      (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not (`self.Aiming`)))
      (set `self.bUseControllerRotationYaw` (`self.Aiming`))
      (bind _movepc (`GameplayStatics.GetPlayerController` 0))
      (set `self.bRunning` (and (`KismetSystemLibrary.IsValid` _movepc) (`PlayerController.IsInputKeyDown` _movepc (struct :`KeyName` LeftControl)) (not (`self.Aiming`))))
      (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`KismetMathLibrary.SelectFloat` (`self.AimWalkSpeed`) (`KismetMathLibrary.SelectFloat` (`self.RunSpeed`) (`self.WalkSpeed`) (`self.bRunning`)) (`self.Aiming`)))
      (if (and (`self.bRunning`) (!= (`self.HoldAnimState`) 2))
        (set `self.HoldAnimState` 2)
        (set `self.CombatHoldUntil` 0.0))
      (if (and (not (`self.bRunning`)) (== (`self.HoldAnimState`) 2))
        (set `self.HoldAnimState` 1)
        (set `self.CombatHoldUntil` 0.0))
      (bind _holdspeed (`KismetMathLibrary.VSize` (`self.GetVelocity`)))
      (if (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)) (not (`self.Reloading`)) (not (`self.Equipping`)) (>= _returnvalue (`self.CombatHoldUntil`)))
        (set `self.CombatHoldUntil` (+ _returnvalue 1.35))
        (if (> (`self.WeaponSlot`) 2)
          (if (`self.Aiming`)
            (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)
            (elif (and (`self.bRunning`) (> _holdspeed 20.0))
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/Jog/MF_Rifle_Jog_Fwd.MF_Rifle_Jog_Fwd" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)
              (elif (> _holdspeed 20.0)
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/Walk/MF_Rifle_Walk_Fwd.MF_Rifle_Walk_Fwd" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)
                (else
                  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)))))
          (elif (`self.Aiming`)
            (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)
            (elif (and (`self.bRunning`) (> _holdspeed 20.0))
              (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/Jog/MF_Pistol_Jog_Fwd.MF_Pistol_Jog_Fwd" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)
              (elif (> _holdspeed 20.0)
                (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/Walk/MF_Pistol_Walk_Fwd.MF_Pistol_Walk_Fwd" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)
                (else
                  (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS.MF_Pistol_Idle_ADS" "DefaultSlot" 0.12 0.16 1.0 40 0.0 0.0)))))))
      (if (or (== (`self.WeaponSlot`) 0) (`self.Holstered`))
        (set `self.HoldAnimState` 0))"""

if old_tick_move not in dsl:
    (out / "BP_ThirdPersonCharacter_m7cr_tickfail.txt").write_text(dsl, encoding="utf8")
    raise RuntimeError("tick movement needle missing")
dsl = dsl.replace(old_tick_move, new_tick_move, 1)
write_bp(char_path, dsl, "m7cr")

# --- Pedestrian health ---
ped_path = "/Game/Pedestrians/BP_Pedestrian"
ped = d.call_method("Read", (ped_path, "", False)).get_editor_property("dsl") or ""
(out / "BP_Pedestrian_m7cr_before.txt").write_text(ped, encoding="utf8")
ped = ped.replace("(set `self.MaxHealth` 60.0)", "(set `self.MaxHealth` 40.0)")
ped = ped.replace("(set `self.Health` 60.0)", "(set `self.Health` 40.0)")
write_bp(ped_path, ped, "m7cr")

# --- Hostile health ---
host_path = "/Game/Combat/BP_HostileNPC"
host = d.call_method("Read", (host_path, "", False)).get_editor_property("dsl") or ""
(out / "BP_HostileNPC_m7cr_before.txt").write_text(host, encoding="utf8")
host = host.replace("(set `self.MaxHealth` 80.0)", "(set `self.MaxHealth` 44.0)")
host = host.replace("(set `self.Health` 80.0)", "(set `self.Health` 44.0)")
write_bp(host_path, host, "m7cr")

log("done")
