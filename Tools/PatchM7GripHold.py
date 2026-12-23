"""Apply per-weapon grip rotations, socket-based offsets, and hold-pose updates."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7GH " + str(msg))


def write_bp(path, dsl):
    (out / (path.split("/")[-1] + "_m7gh_src.txt")).write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_m7gh.txt")).write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log(path + " compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed " + path)
    return canonical


# Character grip block. Values are filled after live measurement if MEASURED is present.
# Default rotations assume HandGrip_R yaw 90 and barrel along mesh +X.
# Live PIE sample: with identity relative rotation the M1911 barrel pointed along actor -Y
# because HandGrip_R yaw is about -87 while the pawn faces +X. Yaw +90 aligns barrel with aim.
GRIP = {
    1: dict(x=1.8, y=0.4, z=-2.4, pitch=2.0, yaw=90.0, roll=-8.0, leftx=2.2, lefty=-1.4, leftz=6.4, ik=0.55, profile=1, pellets=1),
    2: dict(x=1.2, y=0.3, z=-2.2, pitch=2.0, yaw=90.0, roll=-6.0, leftx=3.6, lefty=0.0, leftz=7.2, ik=0.55, profile=2, pellets=1),
    3: dict(x=36.0, y=1.4, z=0.8, pitch=0.0, yaw=90.0, roll=0.0, leftx=14.0, lefty=0.0, leftz=1.4, ik=1.0, profile=3, pellets=8),
    4: dict(x=18.5, y=1.2, z=1.2, pitch=0.0, yaw=90.0, roll=0.0, leftx=16.0, lefty=0.4, leftz=1.0, ik=1.0, profile=3, pellets=1),
}
try:
    GRIP.update(MEASURED)
except NameError:
    pass

path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""

old = '''      (if (== Slot 1)
        (set `self.GripX` 1.4)
        (set `self.GripY` 1.1)
        (set `self.GripZ` -0.6)
        (set `self.HandlingProfile` 1)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 0.35)
        (set `self.LeftGripX` 1.5)
        (set `self.LeftGripZ` 4.2))
      (if (== Slot 2)
        (set `self.GripX` 0.6)
        (set `self.GripY` 1.0)
        (set `self.GripZ` -0.4)
        (set `self.HandlingProfile` 2)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 0.35)
        (set `self.LeftGripX` 3.2)
        (set `self.LeftGripZ` 5.0))
      (if (== Slot 3)
        (set `self.GripX` 16.0)
        (set `self.GripY` 1.6)
        (set `self.GripZ` -1.8)
        (set `self.HandlingProfile` 3)
        (set `self.PelletCount` 8)
        (set `self.LeftHandIK` 1.0)
        (set `self.LeftGripX` 24.0)
        (set `self.LeftGripZ` 1.6))
      (if (== Slot 4)
        (set `self.GripX` 8.0)
        (set `self.GripY` 1.4)
        (set `self.GripZ` -1.4)
        (set `self.HandlingProfile` 3)
        (set `self.PelletCount` 1)
        (set `self.LeftHandIK` 1.0)
        (set `self.LeftGripX` 20.0)
        (set `self.LeftGripZ` 1.2))
      (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (`KismetMathLibrary.MakeVector` (`self.GripX`) (`self.GripY`) (`self.GripZ`)) false true)
      (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` 0.0) false true)'''

def slot_block(slot):
    g = GRIP[slot]
    return f'''      (if (== Slot {slot})
        (set `self.GripX` {g["x"]})
        (set `self.GripY` {g["y"]})
        (set `self.GripZ` {g["z"]})
        (set `self.GripPitch` {g["pitch"]})
        (set `self.GripYaw` {g["yaw"]})
        (set `self.GripRoll` {g["roll"]})
        (set `self.HandlingProfile` {g["profile"]})
        (set `self.PelletCount` {g["pellets"]})
        (set `self.LeftHandIK` {g["ik"]})
        (set `self.LeftGripX` {g["leftx"]})
        (set `self.LeftGripY` {g["lefty"]})
        (set `self.LeftGripZ` {g["leftz"]}))'''

new = "\n".join(slot_block(s) for s in (1, 2, 3, 4)) + '''
      (`SceneComponent.K2_SetRelativeLocation` (`self.GunMesh`) (`KismetMathLibrary.MakeVector` (`self.GripX`) (`self.GripY`) (`self.GripZ`)) false true)
      (`SceneComponent.K2_SetRelativeRotation` (`self.GunMesh`) (`KismetMathLibrary.MakeRotator` (`self.GripRoll`) (`self.GripPitch`) (`self.GripYaw`)) false true)'''

if old not in dsl:
    raise RuntimeError("character grip marker missing")
dsl = dsl.replace(old, new, 1)

# Keep hold montages refreshing faster so fire/reload recover into the weapon pose.
dsl = dsl.replace("(set `self.CombatHoldUntil` (+ _returnvalue 0.82))", "(set `self.CombatHoldUntil` (+ _returnvalue 0.28))", 1)

canonical = write_bp(path, dsl)
if "GripPitch" not in canonical or "MakeRotator" not in canonical:
    raise RuntimeError("character grip rotation missing after write")

# Hostile pistol uses the same M1911 offsets.
hpath = "/Game/Combat/BP_HostileNPC"
hdsl = d.call_method("Read", (hpath, "", False)).get_editor_property("dsl") or ""
old_h = '''    (`SceneComponent.K2_SetRelativeLocation` _returnvalue (1.4 1.1 -0.6) false true)
    (`SceneComponent.K2_SetRelativeRotation` _returnvalue (`KismetMathLibrary.MakeRotator` 0.0) false true)'''
g = GRIP[1]
new_h = f'''    (`SceneComponent.K2_SetRelativeLocation` _returnvalue ({g["x"]} {g["y"]} {g["z"]}) false true)
    (`SceneComponent.K2_SetRelativeRotation` _returnvalue (`KismetMathLibrary.MakeRotator` {g["roll"]} {g["pitch"]} {g["yaw"]}) false true)'''
if old_h not in hdsl:
    raise RuntimeError("hostile grip marker missing")
hdsl = hdsl.replace(old_h, new_h, 1)
write_bp(hpath, hdsl)

# Weapon child CDOs keep configurable grip rotation for future characters.
for wpath, slot in [
    ("/Game/Combat/BP_Weapon_M1911", 1),
    ("/Game/Combat/BP_Weapon_Revolver", 2),
    ("/Game/Combat/BP_Weapon_Shotgun", 3),
    ("/Game/Combat/BP_Weapon_Rifle", 4),
]:
    bp = a.load_asset(wpath)
    cdo = u.get_default_object(bp.generated_class())
    g = GRIP[slot]
    for name, value in [
        ("grip_pitch", g["pitch"]),
        ("grip_yaw", g["yaw"]),
        ("grip_roll", g["roll"]),
        ("muzzle_forward", {"1": 16.4, "2": 30.2, "3": 60.8, "4": 61.2}[str(slot)]),
    ]:
        try:
            cdo.set_editor_property(name, value)
        except Exception as exc:
            log(wpath + " " + name + " fail " + repr(exc))
    a.save_loaded_asset(bp, False)
    log("cdo " + wpath.split("/")[-1])

log("done")
