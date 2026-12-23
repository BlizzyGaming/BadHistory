"""Drive left-hand weapon IK from the player tick and keep unarmed weight at zero."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)

# Safe unarmed default: IK weight stays 0 until a weapon is held.
rig = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
try:
    rig.remove_member_variable("LeftHandWeight")
except Exception as exc:
    u.log("M7IK remove weight " + repr(exc)[:80])
rig.add_member_variable("LeftHandWeight", "float", True, False, "0.0")
ctrl = rig.get_controller()
try:
    ctrl.set_pin_default_value("LeftHandIKSimple.Weight", "0.000000", True, True, False, False, True)
except Exception as exc:
    u.log("M7IK simple weight " + repr(exc)[:80])
try:
    ctrl.set_pin_default_value("DebugHandL.Weight", "0.000000", True, True, False, False, True)
except Exception:
    pass
u.BlueprintEditorLibrary.compile_blueprint(rig)
u.EditorAssetLibrary.save_loaded_asset(rig, False)

bp_path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
bp = u.EditorAssetLibrary.load_asset(bp_path)
try:
    names = [str(n) for n in bp.list_member_variable_names()] if hasattr(bp, "list_member_variable_names") else []
except Exception:
    names = []
if "CharacterHandlingStyle" not in names:
    try:
        bp.add_member_variable("CharacterHandlingStyle", "int", False, False, "0")
        u.log("M7IK added CharacterHandlingStyle")
    except Exception as exc:
        u.log("M7IK handling style fail " + repr(exc)[:120])

dsl = d.call_method("Read", (bp_path, "", False)).get_editor_property("dsl") or ""
(out / "BP_ThirdPersonCharacter_m7ik_before.txt").write_text(dsl, encoding="utf8")

if "FindControlRigsFromReference" in dsl:
    u.log("M7IK already patched")
else:
    needle = """      (if (and (or (== (`self.WeaponSlot`) 0) (`self.Holstered`)) (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _returnvalue 1.4)) (not (`self.Reloading`)) (>= _returnvalue (`self.CombatIdleUntil`)))
        (set `self.CombatIdleUntil` (+ _returnvalue 1.15))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))"""
    insert = """      (bind _ikweight (`KismetMathLibrary.SelectFloat` (`self.LeftHandIK`) 0.0 (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)) (not (`self.Reloading`)))))
      (bind (_rigs) (`ControlRig.FindControlRigsFromReference` (`self.Mesh`) (`make ControlRigAssetStrongReference`)))
      (if (> (`KismetArrayLibrary.Array_Length` _rigs) 0)
        (bind _ikrig (`KismetArrayLibrary.Array_Get` _rigs 0))
        (`RigVMHost.SetVariableFromString` _ikrig "LeftHandWeight" (`KismetStringLibrary.Conv_DoubleToString` _ikweight))
        (if (> _ikweight 0.01)
          (bind _iklocal (`KismetMathLibrary.InverseTransformLocation` (`SceneComponent.K2_GetComponentToWorld` (`self.Mesh`)) (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "LeftGrip")))
          (`RigHierarchy.SetGlobalTransform` (`ControlRig.GetHierarchy` _ikrig) (`make RigElementKey` "Control" "LeftHandGoal") (`KismetMathLibrary.MakeTransform` _iklocal (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) (1.0 1.0 1.0)) false true false false)))
      (if (and (or (== (`self.WeaponSlot`) 0) (`self.Holstered`)) (not (`self.Aiming`)) (not (`self.Blocking`)) (< (`KismetMathLibrary.VSize` (`self.GetVelocity`)) 12.0) (> (`self.NextAttack`) (- _returnvalue 1.4)) (not (`self.Reloading`)) (>= _returnvalue (`self.CombatIdleUntil`)))
        (set `self.CombatIdleUntil` (+ _returnvalue 1.15))
        (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Combat/Anims/MM_CombatIdle.MM_CombatIdle" "DefaultSlot" 0.15 0.2 1.0 1 0.0 0.0)))))"""
    if needle not in dsl:
        (out / "BP_ThirdPersonCharacter_m7ik_fail.txt").write_text(dsl, encoding="utf8")
        raise RuntimeError("tick needle not found")
    dsl = dsl.replace(needle, insert, 1)
    d.call_method("Write", (bp_path, dsl, ""))

canonical = d.call_method("Read", (bp_path, "", False)).get_editor_property("dsl") or ""
(out / "BP_ThirdPersonCharacter_m7ik.txt").write_text(canonical, encoding="utf8")
ok = u.BlueprintEditorLibrary.compile_blueprint(bp)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.log("M7IK compile=" + str(ok) + " hasFind=" + str("FindControlRigsFromReference" in canonical))
if not ok:
    raise RuntimeError("character compile failed")
