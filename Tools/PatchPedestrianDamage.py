"""Add a minimal pedestrian damage event so player combat can compile."""
import unreal as u

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
path = "/Game/Pedestrians/BP_Pedestrian"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl")
if "ApplyCombatDamage" not in dsl:
    dsl = dsl.replace(
        "(fn `UserConstructionScript`)",
        '''(event `ApplyCombatDamage`
  (params (Amount :type "Float (double-precision)") (DamageKind :type Integer))
  (bind _now (`GameplayStatics.GetTimeSeconds`))
  (if (and (not (`self.bDead`)) (> Amount 0.0) (> (- _now (`self.LastDamageTime`)) 0.08))
    (set `self.LastDamageTime` _now)
    (if (<= (`self.MaxHealth`) 0.0)
      (set `self.MaxHealth` 60.0)
      (set `self.Health` 60.0))
    (set `self.Health` (`KismetMathLibrary.FMax` (- (`self.Health`) Amount) 0.0))
    (set `self.HitUntil` (+ _now 0.4))
    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Rifle/HitReact/MM_HitReact_Front_Lgt_02.MM_HitReact_Front_Lgt_02" "DefaultSlot" 0.08 0.12 1.0 1 0.0 0.0)
    (if (<= (`self.Health`) 0.0)
      (set `self.bDead` true)
      (set `self.Talking` false)
      (`CharacterMovementComponent.DisableMovement` (`self.CharacterMovement`))
      (`Controller.StopMovement` (`self.GetController`))
      (`SkeletalMeshComponent.SetAnimationMode` (`self.Mesh`) "AnimationSingleNode" true)
      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision"))))

(fn `UserConstructionScript`)''',
    )
    bp = a.load_asset(path)
    d.call_method("Write", (path, dsl, ""))
    status = b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    u.log("PEDDMG compile=" + str(status))
else:
    u.log("PEDDMG already present")
