"""Fix pedestrian health init, delayed hostile spawn, and armed loadout setup."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("M7X " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl") or read(path)
    (out / (path.split("/")[-1] + "_m7x.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


def add_bool(path, name):
    bp = a.load_asset(path)
    existing = [str(x).split(".")[-1] for x in b.list_member_variable_names(bp)]
    if name in existing:
        log("have " + name)
        return
    typed = b.get_basic_type_by_name("bool")
    b.add_member_variable(bp, name, typed)
    b.set_blueprint_variable_instance_editable(bp, name, True)
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
    log("added " + name)


# pedestrian health
ped = read("/Game/Pedestrians/BP_Pedestrian")
if "(set `self.MaxHealth` 60.0)" not in ped.split("(event `ApplyCombatDamage`")[0]:
    if "(set `self.NpcRole` 0)" not in ped:
        raise RuntimeError("pedestrian begin play insert missing")
    ped = ped.replace(
        "(set `self.NpcRole` 0)",
        "(set `self.NpcRole` 0)\n  (set `self.MaxHealth` 60.0)\n  (set `self.Health` 60.0)",
        1,
    )
    write("/Game/Pedestrians/BP_Pedestrian", ped)
else:
    log("pedestrian begin play health already set")

# hostile setup event
hostile = read("/Game/Combat/BP_HostileNPC")
if "SetupHostile" not in hostile:
    setup = r'''(event `SetupHostile`
  (if (and (`self.Armed`) (not (`KismetSystemLibrary.IsValid` (`self.GunMesh`))))
    (set `self.MagSize` 8)
    (set `self.LoadedAmmo` 8)
    (set `self.ReserveAmmo` 24)
    (bind _gun (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
    (set `self.GunMesh` _gun)
    (`StaticMeshComponent.SetStaticMesh` _gun "/Engine/BasicShapes/Cube.Cube")
    (`SceneComponent.SetRelativeScale3D` _gun (0.18 0.04 0.08))
    (`PrimitiveComponent.SetCollisionEnabled` _gun "NoCollision")
    (`PrimitiveComponent.SetMaterial` _gun 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
    (`SceneComponent.K2_AttachToComponent` _gun (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)))

'''
    hostile = hostile.replace(
        '''  (if (`self.Armed`)
    (set `self.MagSize` 8)
    (set `self.LoadedAmmo` 8)
    (set `self.ReserveAmmo` 24)
    (bind _returnvalue_2 (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0))))
    (set `self.GunMesh` _returnvalue_2)
    (`StaticMeshComponent.SetStaticMesh` _returnvalue_2 "/Engine/BasicShapes/Cube.Cube")
    (`SceneComponent.SetRelativeScale3D` _returnvalue_2 (0.18 0.04 0.08))
    (`PrimitiveComponent.SetCollisionEnabled` _returnvalue_2 "NoCollision")
    (`PrimitiveComponent.SetMaterial` _returnvalue_2 0 "/Game/LasVegas/Materials/M_LV_Metal.M_LV_Metal")
    (`SceneComponent.K2_AttachToComponent` _returnvalue_2 (`self.Mesh`) "HandGrip_R" "SnapToTarget" "SnapToTarget" "KeepRelative" false)))''',
        "  (`self.SetupHostile`))",
        1,
    )
    if "(`self.SetupHostile`)" not in hostile:
        raise RuntimeError("hostile begin play armed block missing")
    hostile = hostile.replace("(fn `UserConstructionScript`)", setup + "(fn `UserConstructionScript`)", 1)
    write("/Game/Combat/BP_HostileNPC", hostile)
else:
    log("hostile setup already present")

add_bool("/Game/Combat/BP_CombatTestArea", "bSpawned")

area = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickEnabled` true)
  (`self.SetActorTickInterval` 0.05)
  (if (<= (`self.HostileCount`) 0)
    (set `self.HostileCount` 3))
  (if (< (`KismetMathLibrary.VSize` (`self.SpawnA`)) 10.0)
    (set `self.SpawnA` (9050.0 5450.0 111.0)))
  (if (< (`KismetMathLibrary.VSize` (`self.SpawnB`)) 10.0)
    (set `self.SpawnB` (9550.0 5750.0 111.0)))
  (if (< (`KismetMathLibrary.VSize` (`self.SpawnC`)) 10.0)
    (set `self.SpawnC` (9150.0 6050.0 111.0))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (if (not (`self.bSpawned`))
    (set `self.bSpawned` true)
    (`self.SetActorTickEnabled` false)
    (bind _a (`|SpawnActorFromClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C" (`KismetMathLibrary.MakeTransform` (`self.SpawnA`)) "AlwaysSpawn" "MultiplyWithRoot" self null))
    (bind _as_a (cast `/Game/Combat/BP_HostileNPC` _a))
    (set `/Game/Combat/BP_HostileNPC.WeaponSlot` _as_a 0)
    (set `/Game/Combat/BP_HostileNPC.Armed` _as_a false)
    (set `/Game/Combat/BP_HostileNPC.HomePoint` _as_a (`self.SpawnA`))
    (`/Game/Combat/BP_HostileNPC.SetupHostile` _as_a)
    (if (> (`self.HostileCount`) 1)
      (bind _b (`|SpawnActorFromClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C" (`KismetMathLibrary.MakeTransform` (`self.SpawnB`)) "AlwaysSpawn" "MultiplyWithRoot" self null))
      (bind _as_b (cast `/Game/Combat/BP_HostileNPC` _b))
      (set `/Game/Combat/BP_HostileNPC.WeaponSlot` _as_b 1)
      (set `/Game/Combat/BP_HostileNPC.Armed` _as_b true)
      (set `/Game/Combat/BP_HostileNPC.HomePoint` _as_b (`self.SpawnB`))
      (`/Game/Combat/BP_HostileNPC.SetupHostile` _as_b))
    (if (> (`self.HostileCount`) 2)
      (bind _cc (`|SpawnActorFromClass` "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C" (`KismetMathLibrary.MakeTransform` (`self.SpawnC`)) "AlwaysSpawn" "MultiplyWithRoot" self null))
      (bind _as_c (cast `/Game/Combat/BP_HostileNPC` _cc))
      (set `/Game/Combat/BP_HostileNPC.WeaponSlot` _as_c 1)
      (set `/Game/Combat/BP_HostileNPC.Armed` _as_c true)
      (set `/Game/Combat/BP_HostileNPC.HomePoint` _as_c (`self.SpawnC`))
      (`/Game/Combat/BP_HostileNPC.SetupHostile` _as_c))))

(fn `UserConstructionScript`)
'''
write("/Game/Combat/BP_CombatTestArea", area)

area_cls = a.load_blueprint_class("/Game/Combat/BP_CombatTestArea")
area_cdo = u.get_default_object(area_cls)
area_cdo.modify()
area_cdo.set_editor_property("hostile_count", 3)
area_cdo.set_editor_property("spawn_a", u.Vector(9050.0, 5450.0, 111.0))
area_cdo.set_editor_property("spawn_b", u.Vector(9550.0, 5750.0, 111.0))
area_cdo.set_editor_property("spawn_c", u.Vector(9150.0, 6050.0, 111.0))
a.save_loaded_asset(a.load_asset("/Game/Combat/BP_CombatTestArea"), False)
log("test area defaults set")

for path in [
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatTestArea",
]:
    bp = a.load_asset(path)
    log("compile " + path.split("/")[-1] + "=" + str(b.compile_blueprint(bp)))
    a.save_loaded_asset(bp, False)

ped = read("/Game/Pedestrians/BP_Pedestrian")
hostile = read("/Game/Combat/BP_HostileNPC")
area = read("/Game/Combat/BP_CombatTestArea")
log("ped begin health=" + str("(set `self.Health` 60.0)" in ped.split("(event `self.ReceiveTick`")[0]))
log("hostile setup=" + str("SetupHostile" in hostile))
log("area tick spawn=" + str("bSpawned" in area and "SetupHostile" in area))
log("done")
