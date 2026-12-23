"""Invert vehicle pitch so look-up raises the view, and keep gamepad look from recentering."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("LOOKFEEL " + str(msg))


def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl")


def write(path, source):
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, source, ""))
    canonical = result.get_editor_property("dsl")
    (out / (path.split("/")[-1] + "_lookfeel.txt")).write_text(canonical or "", encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log("wrote " + path + " compile=" + str(status))
    return canonical


pawn_path = "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase"
pawn = read(pawn_path)
old_pitch = "(+ (.pitch (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))) ActionValue)"
new_pitch = "(+ (.pitch (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))) (* ActionValue -1.0))"
old_touch = "(+ (.pitch (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))) Axis_Y)"
new_touch = "(+ (.pitch (`SceneComponent.RelativeRotation` (`self.BackSpringArm`))) (* Axis_Y -1.0))"
if old_pitch in pawn:
    pawn = pawn.replace(old_pitch, new_pitch)
elif new_pitch in pawn:
    log("pitch already inverted")
else:
    raise RuntimeError("pitch expression not found")
if old_touch in pawn:
    pawn = pawn.replace(old_touch, new_touch)
elif new_touch in pawn:
    log("touch pitch already inverted")
else:
    raise RuntimeError("touch pitch expression not found")
write(pawn_path, pawn)

silver_path = "/Game/Vehicles/BP_Silverline"
silver = read(silver_path)
(out / "BP_Silverline_lookfeel_before.txt").write_text(silver or "", encoding="utf8")
old_look = """    (if (> (+ (`KismetMathLibrary.Abs` _deltax) (`KismetMathLibrary.Abs` _deltay)) 0.01)
      (set `self.LastLook` (`GameplayStatics.GetTimeSeconds`)))"""
new_look = """    (if (or (> (+ (`KismetMathLibrary.Abs` _deltax) (`KismetMathLibrary.Abs` _deltay)) 0.01) (> (+ (`KismetMathLibrary.Abs` (`PlayerController.GetInputAnalogKeyState` _returnvalue (struct :`KeyName` Gamepad_RightX))) (`KismetMathLibrary.Abs` (`PlayerController.GetInputAnalogKeyState` _returnvalue (struct :`KeyName` Gamepad_RightY)))) 0.15))
      (set `self.LastLook` (`GameplayStatics.GetTimeSeconds`)))"""
if old_look in silver:
    write(silver_path, silver.replace(old_look, new_look))
elif "Gamepad_RightY" in silver:
    log("silver look delay already patched")
else:
    raise RuntimeError("silver look delay block not found")

for path in [
    "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase",
    "/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar",
    "/Game/Vehicles/BP_Silverline",
    "/Game/Traffic/BP_TrafficCar",
]:
    log("compile " + path + " " + str(b.compile_blueprint(a.load_asset(path))))
log("done")
