"""Create the Milestone 6 civilian traffic Blueprints and wire them into CityMode."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M6 " + str(msg))


def create(name, parent):
    path = "/Game/Traffic/" + name
    if not a.does_asset_exist(path):
        factory = u.BlueprintFactory()
        factory.set_editor_property("parent_class", parent)
        bp = u.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Traffic", u.Blueprint, factory)
        a.save_loaded_asset(bp)
        log("created " + path)
    return path


def type_of(kind):
    if kind == "vector":
        return b.get_struct_type(u.Vector.static_struct())
    if kind == "rotator":
        return b.get_struct_type(u.Rotator.static_struct())
    if kind == "actor":
        return b.get_object_reference_type(u.Actor.static_class())
    if kind == "lane":
        return b.get_object_reference_type(a.load_blueprint_class("/Game/Traffic/BP_TrafficLane"))
    if kind == "light":
        return b.get_object_reference_type(a.load_blueprint_class("/Game/Traffic/BP_TrafficLight"))
    if kind == "mesh":
        return b.get_object_reference_type(u.StaticMeshComponent.static_class())
    return b.get_basic_type_by_name(kind)


def add_vars(path, groups):
    bp = a.load_asset(path)
    existing = set()
    try:
        existing = set(str(x) for x in b.get_blueprint_variable_names(bp))
    except Exception:
        existing = set()
    for kind, names in groups.items():
        typed = type_of(kind)
        for name in names.split():
            if name in existing:
                continue
            b.add_member_variable(bp, name, typed)
            try:
                b.set_blueprint_variable_instance_editable(bp, name, True)
            except Exception:
                pass
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_m6.txt")).write_text(canonical, encoding="utf8")
    b.compile_blueprint(bp)
    assert a.save_loaded_asset(bp, False)
    log("wrote " + path + " " + str(len(canonical)))
    return canonical


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


# --- assets ---
lane_path = create("BP_TrafficLane", u.Actor)
light_path = create("BP_TrafficLight", u.Actor)
stop_path = create("BP_StopSign", u.Actor)
car_path = create("BP_TrafficCar", a.load_blueprint_class("/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar"))
mgr_path = create("BP_TrafficManager", u.Actor)

add_vars(lane_path, {
    "vector": "StartPoint EndPoint",
    "lane": "Next0 Next1 Next2",
    "light": "Light",
    "float": "SpeedLimit Yaw",
    "int": "Control Axis",
    "bool": "Crossing",
})
add_vars(light_path, {
    "int": "Phase",
    "float": "PhaseTime CycleNS CycleEW",
    "bool": "DebugVisuals",
    "mesh": "LampMesh",
})
add_vars(car_path, {
    "lane": "CurrentLane ChosenLane",
    "vector": "TargetPoint LastPoint SeatOffset",
    "rotator": "SeatRotation",
    "int": "Personality VehicleRole ReactionHold",
    "float": "CruiseSpeed FollowGap Patience BlockedTime StuckTime StopUntil RecoverUntil LastHorn ImpactUntil CheckTime DesiredSpeed SteerInput DistEnd HornReactUntil SeatScale",
    "bool": "StopDone HonkHeld",
})
add_vars(mgr_path, {
    "int": "MaxActive TargetCount ActiveCount StripLights SpawnCursor ScanIndex",
    "float": "MinSpawnDistance ViewSpawnDistance CullRange NextSpawn SpawnHeight",
    "actor": "SpawnLane",
    "bool": "DebugVisuals",
})

# defaults
light_cdo = u.get_default_object(a.load_blueprint_class(light_path))
light_cdo.modify()
light_cdo.set_editor_property("cycle_ns", 8.0)
light_cdo.set_editor_property("cycle_ew", 8.0)
a.save_loaded_asset(a.load_asset(light_path), False)

mgr_cdo = u.get_default_object(a.load_blueprint_class(mgr_path))
mgr_cdo.modify()
for key, value in {
    "max_active": 20,
    "target_count": 18,
    "min_spawn_distance": 4200.0,
    "view_spawn_distance": 6800.0,
    "cull_range": 17500.0,
    "spawn_height": 68.0,
    "strip_lights": 1,
}.items():
    mgr_cdo.set_editor_property(key, value)
a.save_loaded_asset(a.load_asset(mgr_path), False)

car_cdo = u.get_default_object(a.load_blueprint_class(car_path))
car_cdo.modify()
car_cdo.set_editor_property("auto_possess_player", u.AutoReceiveInput.DISABLED)
car_cdo.set_editor_property("auto_possess_ai", u.AutoPossessAI.DISABLED)
car_cdo.set_editor_property("vehicle_role", 0)
a.save_loaded_asset(a.load_asset(car_path), False)

# --- road graph ---
NS = [-12400.0, 0.0, 12400.0]
EW = [-12400.0, 0.0, 12400.0]
NS_BREAKS = [-19000.0, -12400.0, 0.0, 12400.0, 19000.0]
EW_BREAKS = [-19000.0, -12400.0, 0.0, 12400.0, 20000.0]
INSET = 1150.0


def offset_for(center):
    return 550.0 if abs(center) < 1.0 else 380.0


def is_intersection_y(y):
    return any(abs(y - v) < 1.0 for v in EW)


def is_intersection_x(x):
    return any(abs(x - v) < 1.0 for v in NS)


lanes = []


def add_lane(sx, sy, ex, ey, yaw, axis, control, crossing):
    lanes.append({
        "start": (sx, sy, 55.0),
        "end": (ex, ey, 55.0),
        "yaw": yaw,
        "axis": axis,
        "control": control,
        "crossing": crossing,
        "next": [],
        "light": None,
    })


for x in NS:
    o = offset_for(x)
    for i in range(len(NS_BREAKS) - 1):
        y0, y1 = NS_BREAKS[i], NS_BREAKS[i + 1]
        n0 = y0 + (INSET if is_intersection_y(y0) else 0.0)
        n1 = y1 - (INSET if is_intersection_y(y1) else 0.0)
        s0 = y1 - (INSET if is_intersection_y(y1) else 0.0)
        s1 = y0 + (INSET if is_intersection_y(y0) else 0.0)
        n_ctrl = 1 if (is_intersection_y(y1) and abs(x) < 1.0) else (2 if is_intersection_y(y1) else 0)
        s_ctrl = 1 if (is_intersection_y(y0) and abs(x) < 1.0) else (2 if is_intersection_y(y0) else 0)
        add_lane(x + o, n0, x + o, n1, 90.0, 0, n_ctrl, is_intersection_y(y1))
        add_lane(x - o, s0, x - o, s1, -90.0, 0, s_ctrl, is_intersection_y(y0))

for y in EW:
    o = offset_for(y)
    for i in range(len(EW_BREAKS) - 1):
        x0, x1 = EW_BREAKS[i], EW_BREAKS[i + 1]
        e0 = x0 + (INSET if is_intersection_x(x0) else 0.0)
        e1 = x1 - (INSET if is_intersection_x(x1) else 0.0)
        w0 = x1 - (INSET if is_intersection_x(x1) else 0.0)
        w1 = x0 + (INSET if is_intersection_x(x0) else 0.0)
        e_ctrl = 1 if (is_intersection_x(x1) and abs(y) < 1.0) else (2 if is_intersection_x(x1) else 0)
        w_ctrl = 1 if (is_intersection_x(x0) and abs(y) < 1.0) else (2 if is_intersection_x(x0) else 0)
        add_lane(e0, y - o, e1, y - o, 0.0, 1, e_ctrl, is_intersection_x(x1))
        add_lane(w0, y + o, w1, y + o, 180.0, 1, w_ctrl, is_intersection_x(x0))


def heading(lane):
    return lane["yaw"]


def near(a, b, tol=1600.0):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 <= tol


for i, lane in enumerate(lanes):
    end = lane["end"]
    cands = []
    for j, other in enumerate(lanes):
        if i == j:
            continue
        if near(end, other["start"], 2500.0):
            delta = abs((heading(other) - heading(lane) + 180.0) % 360.0 - 180.0)
            if delta < 25.0 or 70.0 < delta < 110.0 or delta > 155.0:
                cands.append((delta, j))
    cands.sort()
    # Prefer straight, then right/left, then U-turn.
    ordered = [j for dlt, j in cands if dlt < 25.0] + [j for dlt, j in cands if 70.0 < dlt < 110.0] + [j for dlt, j in cands if dlt > 155.0]
    lane["next"] = ordered[:3]
    if lane["control"] == 1:
        # Strip intersection lights live at x=0.
        ix = 0.0
        iy = end[1] if lane["axis"] == 0 else end[1]
        if lane["axis"] == 0:
            iy = min(EW, key=lambda v: abs(v - end[1]))
        else:
            iy = min(EW, key=lambda v: abs((lane["start"][1] + lane["end"][1]) * 0.5 - v))
            ix = min(NS, key=lambda v: abs(end[0] - v))
        lane["light"] = (ix, iy)

lights = [(0.0, y) for y in EW]
stops = [(x, y) for x in NS if abs(x) > 1.0 for y in EW]

log("lanes " + str(len(lanes)) + " lights " + str(len(lights)) + " stops " + str(len(stops)))
missing = [i for i, lane in enumerate(lanes) if not lane["next"]]
if missing:
    raise RuntimeError("lanes missing exits: " + str(missing))

# --- graphs ---
light_dsl = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickInterval` 0.1)
  (`self.SetActorEnableCollision` false)
  (set `self.Phase` 0)
  (set `self.PhaseTime` 0.0)
  (bind lamp (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 420.0))))
  (`StaticMeshComponent.SetStaticMesh` lamp "/Engine/BasicShapes/Sphere.Sphere")
  (`SceneComponent.SetWorldScale3D` lamp (0.55 0.55 0.55))
  (`PrimitiveComponent.SetCollisionEnabled` lamp "NoCollision")
  (set `self.LampMesh` lamp)
  (`SceneComponent.SetVisibility` lamp (`self.DebugVisuals`) false))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (set `self.PhaseTime` (+ (`self.PhaseTime`) DeltaSeconds))
  (if (`KismetSystemLibrary.IsValid` (`self.LampMesh`))
    (`SceneComponent.SetVisibility` (`self.LampMesh`) (`self.DebugVisuals`) false))
  (if (and (== (`self.Phase`) 0) (> (`self.PhaseTime`) (`self.CycleNS`)))
    (set `self.Phase` 1)
    (set `self.PhaseTime` 0.0)
    (elif (and (== (`self.Phase`) 1) (> (`self.PhaseTime`) 2.0))
      (set `self.Phase` 2)
      (set `self.PhaseTime` 0.0)
      (elif (and (== (`self.Phase`) 2) (> (`self.PhaseTime`) (`self.CycleEW`)))
        (set `self.Phase` 3)
        (set `self.PhaseTime` 0.0)
        (elif (and (== (`self.Phase`) 3) (> (`self.PhaseTime`) 2.0))
          (set `self.Phase` 0)
          (set `self.PhaseTime` 0.0))))))
'''
write(light_path, light_dsl)

stop_dsl = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorEnableCollision` false)
  (bind post (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 140.0))))
  (`StaticMeshComponent.SetStaticMesh` post "/Engine/BasicShapes/Cube.Cube")
  (`SceneComponent.SetWorldScale3D` post (0.12 0.12 2.6))
  (bind sign (`|AddComponentByClass` self "/Script/Engine.StaticMeshComponent" false (`KismetMathLibrary.MakeTransform` (0.0 0.0 280.0))))
  (`StaticMeshComponent.SetStaticMesh` sign "/Engine/BasicShapes/Cube.Cube")
  (`SceneComponent.SetWorldScale3D` sign (0.08 0.7 0.7)))
'''
write(stop_path, stop_dsl)

lane_dsl = r'''(event `self.ReceiveBeginPlay`
  (`self.SetActorTickEnabled` false)
  (`self.SetActorEnableCollision` false))
'''
write(lane_path, lane_dsl)

car_dsl = r'''(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  (`self.SpawnDefaultController`)
  (`PrimitiveComponent.SetNotifyRigidBodyCollision` (`self.Mesh`) true)
  (`ChaosVehicleMovementComponent.SetHandbrakeInput` (`self.VehicleMovementComponent`) false)
  (`ChaosVehicleMovementComponent.SetUseAutomaticGears` (`self.VehicleMovementComponent`) true)
  (`self.SetActorTickInterval` (`KismetMathLibrary.RandomFloatInRange` 0.05 0.08))
  (set `self.Personality` (`KismetMathLibrary.RandomInteger` 4))
  (set `self.VehicleRole` 0)
  (set `self.CruiseSpeed` (`KismetMathLibrary.SelectFloat` 1280.0 (`KismetMathLibrary.SelectFloat` 1120.0 (`KismetMathLibrary.SelectFloat` 940.0 760.0 (== (`self.Personality`) 1)) (== (`self.Personality`) 2)) (== (`self.Personality`) 3)))
  (set `self.FollowGap` (`KismetMathLibrary.SelectFloat` 620.0 (`KismetMathLibrary.SelectFloat` 780.0 (`KismetMathLibrary.SelectFloat` 1040.0 1380.0 (== (`self.Personality`) 1)) (== (`self.Personality`) 2)) (== (`self.Personality`) 3)))
  (set `self.Patience` (`KismetMathLibrary.SelectFloat` 1.6 (`KismetMathLibrary.SelectFloat` 2.4 (`KismetMathLibrary.SelectFloat` 3.4 4.6 (== (`self.Personality`) 1)) (== (`self.Personality`) 2)) (== (`self.Personality`) 3)))
  (set `self.LastPoint` (`self.K2_GetActorLocation`))
  (set `self.CheckTime` (+ (`GameplayStatics.GetTimeSeconds`) 1.4))
  (bind paint (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Mesh`) 0 null "None"))
  (if (`KismetSystemLibrary.IsValid` paint)
    (`MaterialInstanceDynamic.SetVectorParameterValue` paint "Paint Tint" (`KismetMathLibrary.MakeColor` (`KismetMathLibrary.RandomFloatInRange` 0.08 0.82) (`KismetMathLibrary.RandomFloatInRange` 0.07 0.55) (`KismetMathLibrary.RandomFloatInRange` 0.05 0.38))))
  (bind driver (`|AddComponentByClass` self "/Script/Engine.SkeletalMeshComponent" false (`KismetMathLibrary.MakeTransform` (`self.SeatOffset`) (`self.SeatRotation`) (`KismetMathLibrary.MakeVector` (`self.SeatScale`) (`self.SeatScale`) (`self.SeatScale`)))))
  (if (`KismetMathLibrary.RandomBool`)
    (`SkeletalMeshComponent.SetSkeletalMeshAsset` driver "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple")
    (else
      (`SkeletalMeshComponent.SetSkeletalMeshAsset` driver "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")))
  (`SceneComponent.K2_AttachToComponent` driver (`self.Mesh`) "None" "KeepRelative" "KeepRelative" "KeepRelative" false)
  (`SceneComponent.K2_SetRelativeLocation` driver (`self.SeatOffset`) false true)
  (`SceneComponent.K2_SetRelativeRotation` driver (`self.SeatRotation`) false true)
  (`SceneComponent.SetRelativeScale3D` driver (`KismetMathLibrary.MakeVector` (`self.SeatScale`) (`self.SeatScale`) (`self.SeatScale`)))
  (`PrimitiveComponent.SetCollisionEnabled` driver "NoCollision")
  (`PrimitiveComponent.SetCollisionProfileName` driver "NoCollision" false)
  (`SkeletalMeshComponent.SetAnimationMode` driver "AnimationSingleNode" true)
  (`SkeletalMeshComponent.PlayAnimation` driver "/Game/Traffic/MM_DriverSit.MM_DriverSit" true))

(event `Impact` :!signature `self.OnActorHit`
  (params (SelfActor :type "Actor Object Reference") (OtherActor :type "Actor Object Reference") (NormalImpulse :type "Vector Structure") (Hit :type "HitResult Structure (by ref)"))
  (if (> (`KismetMathLibrary.VSize` NormalImpulse) 180000.0)
    (set `self.ImpactUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.8))
    (set `self.RecoverUntil` (+ (`GameplayStatics.GetTimeSeconds`) 1.1))
    (bind peds (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    (for ped peds
      (bind _asbp_pedestrian (cast `/Game/Pedestrians/BP_Pedestrian` ped))
      (if (< (`self.GetDistanceTo` _asbp_pedestrian) 1750.0)
        (set `/Game/Pedestrians/BP_Pedestrian.DangerPoint` _asbp_pedestrian (`self.K2_GetActorLocation`))
        (set `/Game/Pedestrians/BP_Pedestrian.ImpactUntil` _asbp_pedestrian (+ (`GameplayStatics.GetTimeSeconds`) 0.7))
        (set `/Game/Pedestrians/BP_Pedestrian.ReactUntil` _asbp_pedestrian 0.0)))))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (`parent.ReceiveTick` DeltaSeconds)
  (bind now (`GameplayStatics.GetTimeSeconds`))
  (bind loc (`self.K2_GetActorLocation`))
  (bind hero (`GameplayStatics.GetPlayerPawn` 0))
  (bind speed (`KismetMathLibrary.VSize` (`self.GetVelocity`)))
  (bind move (`self.VehicleMovementComponent`))
  (if (`KismetSystemLibrary.IsValid` hero)
    (`self.SetActorTickInterval` (`KismetMathLibrary.SelectFloat` 0.18 0.06 (> (`self.GetDistanceTo` hero) 9000.0))))
  (if (not (`KismetSystemLibrary.IsValid` (`self.CurrentLane`)))
    (`ChaosVehicleMovementComponent.SetThrottleInput` move 0.0)
    (`ChaosVehicleMovementComponent.SetBrakeInput` move 1.0)
    (elif (< (`KismetMathLibrary.Dot_VectorVector` (`SceneComponent.GetUpVector` (`self.Mesh`)) (0.0 0.0 1.0)) 0.15)
      (if (and (`KismetSystemLibrary.IsValid` hero) (or (> (`self.GetDistanceTo` hero) 7000.0) (not (`self.WasRecentlyRendered` 1.2))))
        (`self.K2_DestroyActor`)
        (else
          (`self.K2_SetActorTransform` (`KismetMathLibrary.MakeTransform` (+ loc (0.0 0.0 40.0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`self.K2_GetActorRotation`)))) false true)))
      (else
        (set `self.TargetPoint` (`/Game/Traffic/BP_TrafficLane.EndPoint` (`self.CurrentLane`)))
        (if (< (`KismetMathLibrary.Vector_Distance2D` loc (`self.TargetPoint`)) 320.0)
          (bind pick (`KismetMathLibrary.RandomInteger` 3))
          (set `self.ChosenLane` (`/Game/Traffic/BP_TrafficLane.Next0` (`self.CurrentLane`)))
          (if (and (== pick 1) (`KismetSystemLibrary.IsValid` (`/Game/Traffic/BP_TrafficLane.Next1` (`self.CurrentLane`))))
            (set `self.ChosenLane` (`/Game/Traffic/BP_TrafficLane.Next1` (`self.CurrentLane`))))
          (if (and (== pick 2) (`KismetSystemLibrary.IsValid` (`/Game/Traffic/BP_TrafficLane.Next2` (`self.CurrentLane`))))
            (set `self.ChosenLane` (`/Game/Traffic/BP_TrafficLane.Next2` (`self.CurrentLane`))))
          (if (not (`KismetSystemLibrary.IsValid` (`self.ChosenLane`)))
            (set `self.ChosenLane` (`/Game/Traffic/BP_TrafficLane.Next0` (`self.CurrentLane`))))
          (if (`KismetSystemLibrary.IsValid` (`self.ChosenLane`))
            (set `self.CurrentLane` (`self.ChosenLane`))
            (set `self.StopDone` false)
            (set `self.TargetPoint` (`/Game/Traffic/BP_TrafficLane.EndPoint` (`self.CurrentLane`)))))
        (bind look (`KismetMathLibrary.VLerp` loc (`self.TargetPoint`) 0.28))
        (bind aim (`KismetMathLibrary.FindLookAtRotation` loc look))
        (bind yawDelta (`KismetMathLibrary.NormalizedDeltaRotator` aim (`self.K2_GetActorRotation`)))
        (set `self.SteerInput` (`KismetMathLibrary.FClamp` (/ (.yaw yawDelta) 38.0) -1.0 1.0))
        (set `self.DesiredSpeed` (`self.CruiseSpeed`))
        (if (> (`KismetMathLibrary.Abs` (`self.SteerInput`)) 0.32)
          (set `self.DesiredSpeed` (* (`self.DesiredSpeed`) 0.52)))
        (set `self.DistEnd` (`KismetMathLibrary.Vector_Distance2D` loc (`self.TargetPoint`)))
        (if (< (`self.DistEnd`) 980.0)
          (set `self.DesiredSpeed` (* (`self.DesiredSpeed`) 0.72)))
        (if (and (== (`/Game/Traffic/BP_TrafficLane.Control` (`self.CurrentLane`)) 1) (`KismetSystemLibrary.IsValid` (`/Game/Traffic/BP_TrafficLane.Light` (`self.CurrentLane`))) (< (`self.DistEnd`) 1450.0))
          (bind phase (`/Game/Traffic/BP_TrafficLight.Phase` (`/Game/Traffic/BP_TrafficLane.Light` (`self.CurrentLane`))))
          (bind ns (== (`/Game/Traffic/BP_TrafficLane.Axis` (`self.CurrentLane`)) 0))
          (if (or (and ns (>= phase 2)) (and (not ns) (< phase 2)))
            (set `self.DesiredSpeed` 0.0)
            (elif (or (and ns (== phase 1)) (and (not ns) (== phase 3)))
              (if (> (`self.DistEnd`) 520.0)
                (set `self.DesiredSpeed` (* (`self.DesiredSpeed`) 0.35))))))
        (if (and (== (`/Game/Traffic/BP_TrafficLane.Control` (`self.CurrentLane`)) 2) (< (`self.DistEnd`) 780.0) (not (`self.StopDone`)))
          (set `self.DesiredSpeed` 0.0)
          (if (< speed 45.0)
            (if (<= (`self.StopUntil`) 0.0)
              (set `self.StopUntil` (+ now 1.15)))
            (if (> now (`self.StopUntil`))
              (set `self.StopDone` true)
              (set `self.StopUntil` 0.0))))
        (bind eye (+ loc (0.0 0.0 95.0)))
        (bind ahead (+ eye (* (`self.GetActorForwardVector`) (+ (`self.FollowGap`) 420.0))))
        (bind close (+ eye (* (`self.GetActorForwardVector`) 310.0)))
        (bind (_hit _blocked) (`KismetSystemLibrary.SphereTraceSingle` (+ eye (* (`self.GetActorForwardVector`) 180.0)) ahead 70.0 "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
        (bind (_hit2 _close) (`KismetSystemLibrary.SphereTraceSingle` (+ eye (* (`self.GetActorForwardVector`) 140.0)) close 62.0 "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
        (if _close
          (set `self.DesiredSpeed` 0.0)
          (set `self.BlockedTime` (+ (`self.BlockedTime`) DeltaSeconds))
          (elif _blocked
            (set `self.DesiredSpeed` (`KismetMathLibrary.FMin` (`self.DesiredSpeed`) (+ (* speed 0.42) 90.0)))
            (set `self.BlockedTime` (+ (`self.BlockedTime`) (* DeltaSeconds 0.45)))
            (elif (and (`/Game/Traffic/BP_TrafficLane.Crossing` (`self.CurrentLane`)) (< (`self.DistEnd`) 980.0))
              (bind peds (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
              (for ped peds
                (if (< (`self.GetDistanceTo` ped) 720.0)
                  (set `self.DesiredSpeed` 0.0)
                  (set `self.BlockedTime` (+ (`self.BlockedTime`) DeltaSeconds))))
              (if (> (`self.BlockedTime`) (+ (`self.Patience`) 2.4))
                (set `self.DesiredSpeed` (* (`self.CruiseSpeed`) 0.22)))
              (else
                (set `self.BlockedTime` 0.0)))))
        (if (> (`self.BlockedTime`) (`self.Patience`))
          (if (not (`self.HonkHeld`))
            (set `self.HonkHeld` true)
            (set `self.LastHorn` (+ now 0.7))
            (`GameplayStatics.PlaySound2D` "/Game/Vehicles/Audio/Horn.Horn" 0.42 1.0 0.0 null self false)
            (bind honkPeds (`GameplayStatics.GetAllActorsOfClass` "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
            (for ped2 honkPeds
              (bind _asbp_pedestrian_2 (cast `/Game/Pedestrians/BP_Pedestrian` ped2))
              (if (< (`self.GetDistanceTo` _asbp_pedestrian_2) 1550.0)
                (set `/Game/Pedestrians/BP_Pedestrian.LastHorn` _asbp_pedestrian_2 (+ now 0.65)))))
          (elif (< (`self.BlockedTime`) 0.2)
            (set `self.HonkHeld` false)))
        (if (< now (`self.HornReactUntil`))
          (set `self.DesiredSpeed` (* (`self.DesiredSpeed`) 0.38)))
        (if (< now (`self.RecoverUntil`))
          (set `self.DesiredSpeed` 0.0))
        (`ChaosVehicleMovementComponent.SetSteeringInput` move (`self.SteerInput`))
        (`ChaosVehicleMovementComponent.SetHandbrakeInput` move false)
        (if (> speed (+ (`self.DesiredSpeed`) 80.0))
          (`ChaosVehicleMovementComponent.SetThrottleInput` move 0.0)
          (`ChaosVehicleMovementComponent.SetBrakeInput` move (`KismetMathLibrary.FClamp` (/ (- speed (`self.DesiredSpeed`)) 700.0) 0.25 1.0))
          (`self.BrakeLights` true)
          (elif (< speed (- (`self.DesiredSpeed`) 60.0))
            (`ChaosVehicleMovementComponent.SetBrakeInput` move 0.0)
            (`ChaosVehicleMovementComponent.SetThrottleInput` move (`KismetMathLibrary.FClamp` (/ (- (`self.DesiredSpeed`) speed) 900.0) 0.28 0.86))
            (`self.BrakeLights` false)
            (else
              (`ChaosVehicleMovementComponent.SetThrottleInput` move 0.18)
              (`ChaosVehicleMovementComponent.SetBrakeInput` move 0.0)
              (`self.BrakeLights` false))))
        (if (> now (`self.CheckTime`))
          (if (< (`KismetMathLibrary.Vector_Distance2D` loc (`self.LastPoint`)) 70.0)
            (set `self.StuckTime` (+ (`self.StuckTime`) 1.4))
            (else
              (set `self.StuckTime` 0.0)))
          (set `self.LastPoint` loc)
          (set `self.CheckTime` (+ now 1.4)))
        (if (> (`self.StuckTime`) 4.2)
          (if (and (`KismetSystemLibrary.IsValid` hero) (or (> (`self.GetDistanceTo` hero) 6500.0) (not (`self.WasRecentlyRendered` 1.0))))
            (`self.K2_DestroyActor`)
            (else
              (`ChaosVehicleMovementComponent.SetTargetGear` move -1 true)
              (`ChaosVehicleMovementComponent.SetThrottleInput` move 0.35)
              (if (> (`self.StuckTime`) 7.0)
                (`self.K2_SetActorTransform` (`KismetMathLibrary.MakeTransform` (`/Game/Traffic/BP_TrafficLane.StartPoint` (`self.CurrentLane`)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`/Game/Traffic/BP_TrafficLane.Yaw` (`self.CurrentLane`)))) false true)
                (set `self.StuckTime` 0.0)))))))))
'''
write(car_path, car_dsl)

# Manager BeginPlay generated from the lane table.
mgr = ["(event `self.ReceiveBeginPlay`", "  (`self.EnableInput` (`GameplayStatics.GetPlayerController` 0))", "  (`self.SetActorTickInterval` 0.45)"]
light_ids = {}
for i, (x, y) in enumerate(lights):
    mgr.append('  (bind light%d (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (%.1f %.1f 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))' % (i, x, y))
    mgr.append('  (set `/Game/Traffic/BP_TrafficLight.DebugVisuals` light%d (`self.DebugVisuals`))' % i)
    light_ids[(x, y)] = "light%d" % i
for i, (x, y) in enumerate(stops):
    mgr.append('  (`|SpawnActorFromClass` "/Game/Traffic/BP_StopSign.BP_StopSign_C" (`KismetMathLibrary.MakeTransform` (%.1f %.1f 20.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)' % (x + 1180.0, y + 1180.0))
for i, lane in enumerate(lanes):
    sx, sy, sz = lane["start"]
    mgr.append('  (bind lane%d (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLane.BP_TrafficLane_C" (`KismetMathLibrary.MakeTransform` (%.1f %.1f %.1f) (struct :`Yaw` %.1f)) "AlwaysSpawn" "MultiplyWithRoot" self null))' % (i, sx, sy, sz, lane["yaw"]))
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.StartPoint` lane%d (%.1f %.1f %.1f))" % (i, sx, sy, sz))
    ex, ey, ez = lane["end"]
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.EndPoint` lane%d (%.1f %.1f %.1f))" % (i, ex, ey, ez))
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.Yaw` lane%d %.1f)" % (i, lane["yaw"]))
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.Axis` lane%d %d)" % (i, lane["axis"]))
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.Control` lane%d %d)" % (i, lane["control"]))
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.Crossing` lane%d %s)" % (i, "true" if lane["crossing"] else "false"))
    mgr.append("  (set `/Game/Traffic/BP_TrafficLane.SpeedLimit` lane%d 1100.0)" % i)
    if lane["control"] == 1 and lane["light"] in light_ids:
        mgr.append("  (set `/Game/Traffic/BP_TrafficLane.Light` lane%d %s)" % (i, light_ids[lane["light"]]))
for i, lane in enumerate(lanes):
    for slot, nxt in enumerate(lane["next"]):
        mgr.append("  (set `/Game/Traffic/BP_TrafficLane.Next%d` lane%d lane%d)" % (slot, i, nxt))
mgr.append(")")
mgr.append("")
mgr.append(r'''(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind hero (`GameplayStatics.GetPlayerPawn` 0))
  (bind cars (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
  (set `self.ActiveCount` 0)
  (for car cars
    (set `self.ActiveCount` (+ (`self.ActiveCount`) 1))
    (if (and (`KismetSystemLibrary.IsValid` hero) (> (`KismetMathLibrary.Vector_Distance` (`self.K2_GetActorLocation` car) (`self.K2_GetActorLocation` hero)) (`self.CullRange`)) (not (`Actor.WasRecentlyRendered` car 1.2)))
      (`self.K2_DestroyActor` car)
      (set `self.ActiveCount` (- (`self.ActiveCount`) 1))))
  (if (and (`KismetSystemLibrary.IsValid` hero) (< (`self.ActiveCount`) (`self.MaxActive`)) (< (`self.ActiveCount`) (`self.TargetCount`)))
    (bind lanes (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficLane.BP_TrafficLane_C"))
    (set `self.SpawnCursor` (+ (`self.SpawnCursor`) 1))
    (set `self.ScanIndex` 0)
    (for item lanes
      (if (< (`self.ActiveCount`) (`self.TargetCount`))
        (set `self.SpawnLane` item)
        (bind _asbp_traffic_lane (cast `/Game/Traffic/BP_TrafficLane` item))
        (bind start (`/Game/Traffic/BP_TrafficLane.StartPoint` _asbp_traffic_lane))
        (bind finish (`/Game/Traffic/BP_TrafficLane.EndPoint` _asbp_traffic_lane))
        (bind point (`KismetMathLibrary.VLerp` start finish (`KismetMathLibrary.RandomFloat`)))
        (bind dist (`KismetMathLibrary.Vector_Distance` point (`self.K2_GetActorLocation` hero)))
        (bind cam (`GameplayStatics.GetPlayerCameraManager` 0))
        (bind strip (or (< (`KismetMathLibrary.Abs` (.x start)) 900.0) (< (`KismetMathLibrary.Abs` (.y start)) 900.0)))
        (if (and (or strip (`KismetMathLibrary.RandomBool`)) (> dist (`self.MinSpawnDistance`)))
          (if (or (> dist (`self.ViewSpawnDistance`)) (not (`KismetSystemLibrary.IsValid` cam)) (< (`KismetMathLibrary.Dot_VectorVector` (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` cam)) (`KismetMathLibrary.GetDirectionUnitVector` (`PlayerCameraManager.GetCameraLocation` cam) point)) 0.12))
          (bind (_hit _blocked) (`KismetSystemLibrary.SphereTraceSingle` (+ point (0.0 0.0 150.0)) (+ point (0.0 0.0 162.0)) 88.0 "TraceTypeQuery1" false (`|MakeArray` self :!type "Actor Object Reference") "None" true (struct) (struct) 0.0))
          (if (not _blocked)
            (bind spawned (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C" (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` (.x point) (.y point) (`self.SpawnHeight`)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`/Game/Traffic/BP_TrafficLane.Yaw` _asbp_traffic_lane))) "AdjustIfPossibleButDontSpawnIfColliding" "MultiplyWithRoot" self null))
            (if (`KismetSystemLibrary.IsValid` spawned)
              (set `/Game/Traffic/BP_TrafficCar.CurrentLane` spawned _asbp_traffic_lane)
              (set `/Game/Traffic/BP_TrafficCar.TargetPoint` spawned finish)
              (set `self.ActiveCount` (+ (`self.ActiveCount`) 1)))))))
      (set `self.ScanIndex` (+ (`self.ScanIndex`) 1)))))''')
mgr.append("")
mgr.append("(event `Key|H` :consume false")
mgr.append('  (params (Key :type "Key Structure"))')
mgr.append("  (:`Pressed`")
mgr.append("    (if (not (`KismetSystemLibrary.IsValid` (`GameplayStatics.GetPlayerCharacter` 0)))")
mgr.append('      (bind hornCars (`GameplayStatics.GetAllActorsOfClass` "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))')
mgr.append("      (for hornCar hornCars")
mgr.append("        (bind _asbp_traffic_car (cast `/Game/Traffic/BP_TrafficCar` hornCar))")
mgr.append("        (if (< (`Actor.GetDistanceTo` _asbp_traffic_car (`GameplayStatics.GetPlayerPawn` 0)) 1800.0)")
mgr.append("          (set `/Game/Traffic/BP_TrafficCar.HornReactUntil` _asbp_traffic_car (+ (`GameplayStatics.GetTimeSeconds`) 1.15)))))))")
mgr.append("")
mgr.append("(fn `UserConstructionScript`)")
mgr_src = "\n".join(mgr) + "\n"
(out / "BP_TrafficManager_src.txt").write_text(mgr_src, encoding="utf8")
write(mgr_path, mgr_src)

# CityMode now also starts traffic.
write("/Game/Pedestrians/BP_CityMode", '''(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  (`|SpawnActorFromClass` "/Game/Pedestrians/BP_Population.BP_Population_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" self null)
  (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficManager.BP_TrafficManager_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))

(fn `UserConstructionScript`
  (`parent.UserConstructionScript`))
''')

# Pedestrians reuse existing reaction codes and step-aside movement for AI traffic.
ped = read("/Game/Pedestrians/BP_Pedestrian")
log("pedestrian traffic reactions present=" + str("BP_TrafficCar" in ped))

for path in [
    lane_path, light_path, stop_path, car_path, mgr_path,
    "/Game/Pedestrians/BP_CityMode",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_Population",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Vehicles/BP_VegasMode",
]:
    b.compile_blueprint(a.load_asset(path))
    log("compiled " + path)

log("done")
