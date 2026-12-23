"""Patch hostile, pedestrian, director, and WalkRoute after character success."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7P " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    (out / (path.split("/")[-1] + "_m7p_src.txt")).write_text(source or "", encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7p.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def add_vars(path, groups):
    bp = a.load_asset(path)
    existing = set()
    try:
        existing = set(str(x) for x in b.list_member_variable_names(bp))
    except Exception:
        existing = set()
    type_map = {
        "bool": b.get_basic_type_by_name("bool"),
        "int": b.get_basic_type_by_name("int"),
        "float": b.get_basic_type_by_name("float"),
    }
    for kind, names in groups.items():
        typed = type_map[kind]
        for name in names.split():
            if name in existing:
                continue
            try:
                b.add_member_variable(bp, name, typed)
                b.set_blueprint_variable_instance_editable(bp, name, True)
            except Exception as exc:
                log("var skip " + path + " " + name + " " + repr(exc))
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)


def must_replace(text, old, new, label):
    if old not in text:
        raise RuntimeError("missing snippet " + label)
    return text.replace(old, new)


def play(sound, volume="0.85", pitch="1.0"):
    return (
        '(`GameplayStatics.PlaySoundAtLocation` "' + sound + '" (`self.K2_GetActorLocation`) (`self.K2_GetActorRotation`) '
        + volume + " " + pitch + ' 0.0 "/Game/Combat/Audio/SA_Weapon.SA_Weapon" "/Game/Combat/Audio/SC_Weapon.SC_Weapon" self null)'
    )


hostile = "/Game/Combat/BP_HostileNPC"
add_vars(hostile, {"float": "RagdollAt", "bool": "bRagdoll"})
dsl = read(hostile)
if "SM_M1911" not in dsl:
    dsl = must_replace(
        dsl,
        """    (`StaticMeshComponent.SetStaticMesh` _returnvalue "/Engine/BasicShapes/Cube.Cube")
    (`SceneComponent.SetRelativeScale3D` _returnvalue (0.18 0.04 0.08))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
    (`SceneComponent.K2_AttachToComponent` _returnvalue (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)))""",
        """    (`StaticMeshComponent.SetStaticMesh` _returnvalue "/Game/Combat/Weapons/Meshes/SM_M1911.SM_M1911")
    (`SceneComponent.SetRelativeScale3D` _returnvalue (1.0 1.0 1.0))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue 0 "/Game/Combat/Weapons/Materials/M_M1911.M_M1911")
    (`SceneComponent.K2_AttachToComponent` _returnvalue (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)
    (`SceneComponent.K2_SetRelativeLocation` _returnvalue (2.0 2.0 -1.0) false true)))""",
        "hostile gun mesh",
    )
    dsl = must_replace(
        dsl,
        """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision"))))""",
        """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01.MM_Death_Front_01" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
      (set `self.Reloading` false)
      (set `self.bRagdoll` false)
      (set `self.RagdollAt` (+ _returnvalue 0.92))
      (`self.SetActorTickInterval` 0.05))))""",
        "hostile death",
    )
    dsl = must_replace(
        dsl,
        """          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload.MM_Pistol_Reload" "DefaultSlot" 0.1 0.15 1.0 1 0.0 0.0))""",
        """          (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload.MM_Pistol_Reload" "DefaultSlot" 0.1 0.15 1.0 1 0.0 0.0)
          """ + play("/Game/Combat/Audio/SW_M1911_Reload.SW_M1911_Reload", "0.7") + ")",
        "hostile reload sound",
    )
    dsl = must_replace(
        dsl,
        """          (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_4))
          (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_4)))""",
        """          (set `self.LoadedAmmo` (+ (`self.LoadedAmmo`) _returnvalue_4))
          (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) _returnvalue_4))
          """ + play("/Game/Combat/Audio/SW_M1911_ReloadSlide.SW_M1911_ReloadSlide", "0.65") + ")",
        "hostile reload complete",
    )
    dsl = must_replace(
        dsl,
        '(`GameplayStatics.PlaySound2D` "/Game/Vehicles/Audio/Skid.Skid" 0.55 1.0 0.0 null self false)',
        play("/Game/Combat/Audio/SW_M1911_Fire_Near.SW_M1911_Fire_Near", "0.95", "(`KismetMathLibrary.RandomFloatInRange` 0.96 1.05)"),
        "hostile fire sound",
    )
    dsl = must_replace(
        dsl,
        '(`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (+ (+ (`self.K2_GetActorLocation`) (* (`self.GetActorForwardVector`) 70.0)) (0.0 0.0 50.0))) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        '(`|SpawnActorFromClass` "/Game/Combat/BP_CombatFX.BP_CombatFX_C" (`KismetMathLibrary.MakeTransform` (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "Muzzle")) "AlwaysSpawn" "MultiplyWithRoot" self null)',
        "hostile muzzle",
    )
    dsl = must_replace(
        dsl,
        """        (`AIController.MoveToLocation` _asaicontroller (`self.HomePoint`) 60.0 true true true false null true)))))
  (if (`self.bDead`)
    (`Controller.StopMovement` (`self.GetController`))
    (if (and (not (`self.bRagdoll`)) (>= _returnvalue (`self.RagdollAt`)))
      (set `self.bRagdoll` true)
      (`SkeletalMeshComponent.Stop` (`self.Mesh`))
      (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.Mesh`) "QueryAndPhysics")
      (`SkeletalMeshComponent.SetAllBodiesSimulatePhysics` (`self.Mesh`) true)
      (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
      (`PrimitiveComponent.SetEnableGravity` (`self.Mesh`) true)
      (`PrimitiveComponent.SetLinearDamping` (`self.Mesh`) 0.7)
      (`PrimitiveComponent.SetAngularDamping` (`self.Mesh`) 1.6)
      (`PrimitiveComponent.WakeAllRigidBodies` (`self.Mesh`))))""",
        "hostile ragdoll tick",
    )
    write(hostile, dsl)
else:
    log("hostile already patched")

ped = "/Game/Pedestrians/BP_Pedestrian"
add_vars(ped, {"float": "RagdollAt", "bool": "bRagdoll"})
dsl = read(ped)
if "bRagdoll" not in dsl or "SetAllBodiesSimulatePhysics" not in dsl:
    dsl = must_replace(
        dsl,
        """  (if (`self.bDead`)
    (`Controller.StopMovement` _asaicontroller)""",
        """  (if (`self.bDead`)
    (`Controller.StopMovement` _asaicontroller)
    (if (and (not (`self.bRagdoll`)) (>= _returnvalue (`self.RagdollAt`)))
      (set `self.bRagdoll` true)
      (`SkeletalMeshComponent.Stop` (`self.Mesh`))
      (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.Mesh`) "QueryAndPhysics")
      (`SkeletalMeshComponent.SetAllBodiesSimulatePhysics` (`self.Mesh`) true)
      (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
      (`PrimitiveComponent.SetEnableGravity` (`self.Mesh`) true)
      (`PrimitiveComponent.SetLinearDamping` (`self.Mesh`) 0.7)
      (`PrimitiveComponent.SetAngularDamping` (`self.Mesh`) 1.6)
      (`PrimitiveComponent.WakeAllRigidBodies` (`self.Mesh`))))""",
        "ped ragdoll tick",
    )
    dsl = must_replace(
        dsl,
        """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision"))))""",
        """      (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02.MM_Death_Front_02" false)
      (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
      (set `self.Talking` false)
      (set `self.bRagdoll` false)
      (set `self.RagdollAt` (+ _returnvalue 0.95))
      (`self.SetActorTickInterval` 0.05))))""",
        "ped death",
    )
    write(ped, dsl)
else:
    log("ped already patched")

director = "/Game/Combat/BP_CombatDirector"
add_vars(director, {"int": "MaxBodies DeadCount", "float": "MinBodyRange"})
dsl = read(director)
if "MaxBodies" not in dsl:
    dsl = must_replace(
        dsl,
        """  (if (<= (`self.CleanupRange`) 0.0)
    (set `self.CleanupRange` 4800.0)))""",
        """  (if (<= (`self.CleanupRange`) 0.0)
    (set `self.CleanupRange` 4800.0))
  (if (<= (`self.MaxBodies`) 0)
    (set `self.MaxBodies` 10))
  (if (<= (`self.MinBodyRange`) 0.0)
    (set `self.MinBodyRange` 1600.0)))""",
        "director defaults",
    )
    dsl = must_replace(
        dsl,
        """  (if (and (> (`self.DangerUntil`) 0.0) (>= (`GameplayStatics.GetTimeSeconds`) (`self.DangerUntil`)))
    (set `self.DangerKind` 0)))""",
        """  (set `self.DeadCount` 0)
  (bind _outactors_3 (`GameplayStatics.GetAllActorsOfClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
  (for _array_element_3 _outactors_3
    (bind _asbp_hostile_npc_2 (cast `/Game/Combat/BP_HostileNPC` _array_element_3))
    (if (`/Game/Combat/BP_HostileNPC.bDead` _asbp_hostile_npc_2)
      (set `self.DeadCount` (+ (`self.DeadCount`) 1))
      (if (and (> (`self.DeadCount`) (`self.MaxBodies`)) (`KismetSystemLibrary.IsValid` _returnvalue) (> (`self.GetDistanceTo` _asbp_hostile_npc_2 _returnvalue) (`self.MinBodyRange`)) (not (`self.WasRecentlyRendered` _asbp_hostile_npc_2 1.2)))
        (`self.K2_DestroyActor` _asbp_hostile_npc_2))))
  (bind _outactors_4 (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
  (for _array_element_4 _outactors_4
    (bind _asbp_pedestrian_2 (cast `/Game/Pedestrians/BP_Pedestrian` _array_element_4))
    (if (`/Game/Pedestrians/BP_Pedestrian.bDead` _asbp_pedestrian_2)
      (set `self.DeadCount` (+ (`self.DeadCount`) 1))
      (if (and (> (`self.DeadCount`) (`self.MaxBodies`)) (`KismetSystemLibrary.IsValid` _returnvalue) (> (`self.GetDistanceTo` _asbp_pedestrian_2 _returnvalue) (`self.MinBodyRange`)) (not (`self.WasRecentlyRendered` _asbp_pedestrian_2 1.2)))
        (`self.K2_DestroyActor` _asbp_pedestrian_2))))
  (if (and (> (`self.DangerUntil`) 0.0) (>= (`GameplayStatics.GetTimeSeconds`) (`self.DangerUntil`)))
    (set `self.DangerKind` 0)))""",
        "director body cap",
    )
    write(director, dsl)
else:
    log("director already patched")

route = "/Game/Pedestrians/BP_WalkRoute"
dsl = read(route)
if "bDead" not in dsl:
    dsl = must_replace(
        dsl,
        """      (if (and (> (`self.GetDistanceTo` (`self.Resident`) _returnvalue) (`self.CullRange`)) (not (`self.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` _returnvalue_4 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` (`self.Resident`)))) 0.15))
        (`self.K2_DestroyActor` (`self.Resident`))
        (set `self.Resident` null))""",
        """      (if (and (> (`self.GetDistanceTo` (`self.Resident`) _returnvalue) (`self.CullRange`)) (not (`self.WasRecentlyRendered` (`self.Resident`) 1.2)) (< (`KismetMathLibrary.Dot_VectorVector` _returnvalue_4 (`KismetMathLibrary.GetDirectionUnitVector` _returnvalue_3 (`self.K2_GetActorLocation` (`self.Resident`)))) 0.15))
        (if (`/Game/Pedestrians/BP_Pedestrian.bDead` (`self.Resident`))
          (set `self.Resident` null)
          (else
            (`self.K2_DestroyActor` (`self.Resident`))
            (set `self.Resident` null))))""",
        "walkroute keep bodies",
    )
    write(route, dsl)
else:
    log("walkroute already patched")

log("polish rest complete")
