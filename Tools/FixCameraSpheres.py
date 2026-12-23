"""Restore vehicle vertical look and hide traffic-light debug spheres."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("CAMFIX " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_camfix.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status) + " len=" + str(len(canonical or "")))
    return canonical


def existing_vars(bp):
    try:
        return set(str(x) for x in b.get_blueprint_variable_names(bp))
    except Exception:
        return set()


def add_var(path, name, typed):
    bp = a.load_asset(path)
    if name not in existing_vars(bp):
        b.add_member_variable(bp, name, typed)
        try:
            b.set_blueprint_variable_instance_editable(bp, name, True)
        except Exception:
            pass
    b.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)


def make_key(name):
    key = u.Key()
    try:
        key.set_editor_property("key_name", name)
    except Exception:
        try:
            key = u.Key(name)
        except Exception as exc:
            raise RuntimeError("could not make key " + name + " " + repr(exc))
    return key


def mapped_keys(imc, action_name):
    found = []
    data = imc.get_editor_property("default_key_mappings")
    for mapping in data.get_editor_property("mappings"):
        action = mapping.get_editor_property("action")
        if action and action.get_name() == action_name:
            key = mapping.get_editor_property("key")
            try:
                found.append(str(key.get_editor_property("key_name")))
            except Exception:
                found.append(str(key))
    return found


# --- vertical look action and mappings ---
look_src = "/Game/VehicleTemplate/Input/Actions/IA_LookAround"
look_pitch = "/Game/VehicleTemplate/Input/Actions/IA_LookPitch"
if not a.does_asset_exist(look_pitch):
    if not a.duplicate_asset(look_src, look_pitch):
        raise RuntimeError("could not duplicate IA_LookPitch")
    log("created IA_LookPitch")
pitch_action = a.load_asset(look_pitch)
a.save_loaded_asset(pitch_action, False)

mouse_imc = a.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
if "MouseY" not in mapped_keys(mouse_imc, "IA_LookPitch"):
    mouse_imc.map_key(pitch_action, make_key("MouseY"))
    log("mapped MouseY")
a.save_loaded_asset(mouse_imc, False)

default_imc = a.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
if "Gamepad_RightY" not in mapped_keys(default_imc, "IA_LookPitch"):
    default_imc.map_key(pitch_action, make_key("Gamepad_RightY"))
    log("mapped Gamepad_RightY")
a.save_loaded_asset(default_imc, False)
log("mouse maps " + str(mapped_keys(mouse_imc, "IA_LookAround") + mapped_keys(mouse_imc, "IA_LookPitch")))
log("default look maps " + str(mapped_keys(default_imc, "IA_LookAround") + mapped_keys(default_imc, "IA_LookPitch")))

# --- pawn pitch limits ---
pawn_path = "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase"
add_var(pawn_path, "LookPitchMin", b.get_basic_type_by_name("float"))
add_var(pawn_path, "LookPitchMax", b.get_basic_type_by_name("float"))
pawn_cdo = u.get_default_object(a.load_blueprint_class(pawn_path))
pawn_cdo.modify()
pawn_cdo.set_editor_property("look_pitch_min", -35.0)
pawn_cdo.set_editor_property("look_pitch_max", 25.0)
a.save_loaded_asset(a.load_asset(pawn_path), False)

pawn_dsl = read(pawn_path)
old_look = '''(event `EnhancedInput|/Game/VehicleTemplate/Input/Actions/IA_LookAround`
  (params (ActionValue :type "Float (double-precision)") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/VehicleTemplate/Input/Actions/IA_LookAround.IA_LookAround"))
  (:`Triggered`
    ; Camera Controls. The camera will realign to forward facing over time
    (`SceneComponent.K2_AddLocalRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 ActionValue) false false) ; Rotate camera around the vehicle
  ))

(event `/Game/VehicleTemplate/Input/BPI_TouchInterface_Vehicle.Secondary Thumbstick`
  (params (Axis :type "Vector2D Structure"))
  ; Camera Controls. The camera will realign to forward facing over time
  (`SceneComponent.K2_AddLocalRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 Axis_X) false false) ; Rotate camera around the vehicle
)

(event `InterpsToOriginalRotation`
  (bind (_relativerotation_roll _relativerotation_pitch _relativerotation_yaw) (`KismetMathLibrary.BreakRotator` (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))))
  ; Camera Controls. The camera will realign to forward facing over time
  (`SceneComponent.K2_SetRelativeRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`KismetMathLibrary.FInterpTo` _relativerotation_yaw 0.0 (`GameplayStatics.GetWorldDeltaSeconds`) 1.0)) false false) ; Reset camera to original angle
)'''
new_look = '''(event `EnhancedInput|/Game/VehicleTemplate/Input/Actions/IA_LookAround`
  (params (ActionValue :type "Float (double-precision)") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/VehicleTemplate/Input/Actions/IA_LookAround.IA_LookAround"))
  (:`Triggered`
    ; Camera Controls. The camera will realign to forward facing over time
    (`SceneComponent.K2_AddLocalRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 ActionValue) false false) ; Rotate camera around the vehicle
  ))

(event `EnhancedInput|/Game/VehicleTemplate/Input/Actions/IA_LookPitch`
  (params (ActionValue :type "Float (double-precision)") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/VehicleTemplate/Input/Actions/IA_LookPitch.IA_LookPitch"))
  (bind (_pitchroll _pitchpitch _pitchyaw) (`KismetMathLibrary.BreakRotator` (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))))
  (:`Triggered`
    ; Camera Controls. Vertical look stays on the existing spring arm and is clamped.
    (`SceneComponent.K2_SetRelativeRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 (`KismetMathLibrary.FClamp` (+ _pitchpitch ActionValue) (`self.LookPitchMin`) (`self.LookPitchMax`)) _pitchyaw) false false)
  ))

(event `/Game/VehicleTemplate/Input/BPI_TouchInterface_Vehicle.Secondary Thumbstick`
  (params (Axis :type "Vector2D Structure"))
  (bind (_touchroll _touchpitch _touchyaw) (`KismetMathLibrary.BreakRotator` (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))))
  ; Camera Controls. The camera will realign to forward facing over time
  (`SceneComponent.K2_SetRelativeRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 (`KismetMathLibrary.FClamp` (+ _touchpitch Axis_Y) (`self.LookPitchMin`) (`self.LookPitchMax`)) (+ _touchyaw Axis_X)) false false) ; Rotate camera around the vehicle
)

(event `InterpsToOriginalRotation`
  (bind (_relativerotation_roll _relativerotation_pitch _relativerotation_yaw) (`KismetMathLibrary.BreakRotator` (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))))
  ; Camera Controls. The camera will realign to forward facing over time
  (`SceneComponent.K2_SetRelativeRotation` (`self.BackSpringArm`) (`KismetMathLibrary.MakeRotator` 0.0 (`KismetMathLibrary.FInterpTo` _relativerotation_pitch 0.0 (`GameplayStatics.GetWorldDeltaSeconds`) 1.0) (`KismetMathLibrary.FInterpTo` _relativerotation_yaw 0.0 (`GameplayStatics.GetWorldDeltaSeconds`) 1.0)) false false) ; Reset camera to original angle
)'''
if old_look not in pawn_dsl:
    if "IA_LookPitch" in pawn_dsl and "LookPitchMin" in pawn_dsl:
        log("pawn look already patched")
    else:
        raise RuntimeError("pawn look block not found")
else:
    write(pawn_path, pawn_dsl.replace(old_look, new_look))

# --- hide traffic light spheres unless debug is on ---
light_path = "/Game/Traffic/BP_TrafficLight"
add_var(light_path, "DebugVisuals", b.get_basic_type_by_name("bool"))
add_var(light_path, "LampMesh", b.get_object_reference_type(u.StaticMeshComponent.static_class()))
light_cdo = u.get_default_object(a.load_blueprint_class(light_path))
light_cdo.modify()
light_cdo.set_editor_property("debug_visuals", False)
a.save_loaded_asset(a.load_asset(light_path), False)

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

(fn `UserConstructionScript`)
'''
write(light_path, light_dsl)

mgr_path = "/Game/Traffic/BP_TrafficManager"
add_var(mgr_path, "DebugVisuals", b.get_basic_type_by_name("bool"))
mgr_cdo = u.get_default_object(a.load_blueprint_class(mgr_path))
mgr_cdo.modify()
mgr_cdo.set_editor_property("debug_visuals", False)
a.save_loaded_asset(a.load_asset(mgr_path), False)

mgr_dsl = read(mgr_path)
replacements = [
    (
        '(bind _returnvalue (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (0.0 -12400.0 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))',
        '(bind _returnvalue (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (0.0 -12400.0 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))\n  (set `/Game/Traffic/BP_TrafficLight.DebugVisuals` _returnvalue (`self.DebugVisuals`))',
    ),
    (
        '(bind _returnvalue_2 (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))',
        '(bind _returnvalue_2 (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))\n  (set `/Game/Traffic/BP_TrafficLight.DebugVisuals` _returnvalue_2 (`self.DebugVisuals`))',
    ),
    (
        '(bind _returnvalue_3 (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (0.0 12400.0 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))',
        '(bind _returnvalue_3 (`|SpawnActorFromClass` "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C" (`KismetMathLibrary.MakeTransform` (0.0 12400.0 40.0)) "AlwaysSpawn" "MultiplyWithRoot" self null))\n  (set `/Game/Traffic/BP_TrafficLight.DebugVisuals` _returnvalue_3 (`self.DebugVisuals`))',
    ),
]
changed = False
for old, new in replacements:
    if old in mgr_dsl and new not in mgr_dsl:
        mgr_dsl = mgr_dsl.replace(old, new)
        changed = True
if changed:
    write(mgr_path, mgr_dsl)
elif "DebugVisuals" in mgr_dsl:
    log("manager debug flag already patched")
else:
    raise RuntimeError("manager light spawn block not found")

for path in [
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Traffic/BP_TrafficLight",
    "/Game/Traffic/BP_TrafficManager",
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
]:
    status = b.compile_blueprint(a.load_asset(path))
    log("compile " + path + " " + str(status))

log("dirty=" + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
log("done")
