"""Recreate weapon mesh components if they were lost, and keep SelectWeapon safe."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary

path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""

old = '''    (set `self.WeaponSlot` Slot)
    (set `self.Holstered` (== Slot 0))
    (set `self.Aiming` false)
    (set `self.Blocking` false)
    (set `self.Equipping` (> Slot 0))'''

new = '''    (set `self.WeaponSlot` Slot)
    (set `self.Holstered` (== Slot 0))
    (set `self.Aiming` false)
    (set `self.Blocking` false)
    (set `self.Equipping` (> Slot 0))
    (if (not (`KismetStringLibrary.Contains` (`KismetSystemLibrary.GetObjectName` (`self.GunMesh`)) "StaticMesh" true))
      (bind _returnvalue_gun (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
      (set `self.GunMesh` _returnvalue_gun)
      (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_gun "NoCollision")
      (`SceneComponent.SetVisibility` _returnvalue_gun false false))
    (if (not (`KismetStringLibrary.Contains` (`KismetSystemLibrary.GetObjectName` (`self.GunBody`)) "StaticMesh" true))
      (bind _returnvalue_body (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
      (set `self.GunBody` _returnvalue_body)
      (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_body "NoCollision")
      (`SceneComponent.SetVisibility` _returnvalue_body false false))
    (if (not (`KismetStringLibrary.Contains` (`KismetSystemLibrary.GetObjectName` (`self.GunBarrel`)) "StaticMesh" true))
      (bind _returnvalue_barrel (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
      (set `self.GunBarrel` _returnvalue_barrel)
      (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_barrel "NoCollision")
      (`SceneComponent.SetVisibility` _returnvalue_barrel false false))'''

if old not in dsl:
    raise RuntimeError("select weapon marker missing")
if "StaticMesh" in dsl and "returnvalue_gun" in dsl:
    u.log("M7GG already guarded")
else:
    dsl = dsl.replace(old, new, 1)
    (out / "BP_ThirdPersonCharacter_m7gg_src.txt").write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / "BP_ThirdPersonCharacter_m7gg.txt").write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed")
    u.log("M7GG compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed")
u.log("M7GG done")
