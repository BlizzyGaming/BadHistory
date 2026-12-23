"""One-time editor migration from the M7 hold timer to in-place, input-gated locomotion."""
from pathlib import Path
import re
import unreal as u

assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
a = u.EditorAssetLibrary
math = u.MathLibrary
dsl = u.get_default_object(u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset"))
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
saved = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
bp = a.load_asset(path)
source = "/Game/Characters/Mannequins/Anims/"
out = "/Game/Combat/Anims/"

def read():
    return dsl.call_method("Read", (path,"",False)).get_editor_property("dsl")

original = read()
assert "1.35))" in original and "(`self.bRunning`) (!=" in original
(saved/"PreInPlace.txt").write_text(original, encoding="utf8")
text = original

def once(old,new):
    global text
    if text.count(old) != 1:
        raise ValueError(old)
    text = text.replace(old,new)

def build_clip(family,kind):
    # Never change the starter animations, which are used outside combat.
    src = f"{family}/{kind}/MF_{family}_{kind}_Fwd" if kind != "Fire" else f"{family}/MM_{family}_Fire"
    dest = out + f"Armed_{family}_{kind}"
    asset = a.load_asset(dest) if a.does_asset_exist(dest) else a.duplicate_asset(source+src,dest)
    assert asset
    asset.modify()
    asset.set_editor_property("enable_root_motion", False)
    asset.set_editor_property("force_root_lock", True)
    asset.set_editor_property("root_motion_root_lock", u.RootMotionRootLock.ANIM_FIRST_FRAME)
    if kind == "Fire":
        # DefaultSlot replaces the hold, so recoil must include its authored
        # base pose, not be added on top of the unarmed state machine.
        asset.set_editor_property("additive_anim_type",u.AdditiveAnimationType.AAT_NONE)
        once(source+src+"."+src.split("/")[-1],dest+"."+asset.get_name())
    assert a.save_loaded_asset(asset,False)
    assert not u.AnimationLibrary.is_root_motion_enabled(asset)
    return dest+"."+asset.get_name()

anim = "(`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`))"
def play(asset, rate):
    return f'(`AnimInstance.PlaySlotAnimationAsDynamicMontage` {anim} "{asset}" "DefaultSlot" 0.12 0.12 {rate} 10000 0.0 0.0)'

def select_clip(family):
    idle = source+f"{family}/MF_{family}_Idle_ADS.MF_{family}_Idle_ADS"
    walk = build_clip(family,"Walk")
    jog = build_clip(family,"Jog")
    build_clip(family,"Fire")
    # Playback rates taken from the measured original forward root speeds.
    rate = 300.0/(322.5 if family=="Pistol" else 304.3)
    run_rate = 600.0/(600.0 if family=="Pistol" else 622.9)
    return f"""(if (== (`self.HoldAnimState`) 3)
            {play(jog, round(run_rate,4))}
            (elif (== (`self.HoldAnimState`) 2)
              {play(walk,round(rate,4))}
              (elif (== (`self.HoldAnimState`) 4)
                {play(walk,round(rate*0.6,4))}
                (else {play(idle,1.0)}))))"""

rifle = select_clip("Rifle")
pistol = select_clip("Pistol")
stop = f'(`AnimInstance.StopSlotAnimation` {anim} 0.12 "DefaultSlot")'
once("    (set `self.WeaponSlot` Slot)",f"""    (set `self.HoldAnimState` 0)
    (set `self.CombatHoldUntil` 0.0)
    (if (== Slot 0) {stop})
    (set `self.WeaponSlot` Slot)""")
once("        (set `self.Holstered` true)",f"""        (set `self.Holstered` true)
        (set `self.LastWeaponSlot` (`self.WeaponSlot`))
        (set `self.HoldAnimState` 0)
        {stop}""")
once("      (set `self.Reloading` true)", "      (set `self.HoldAnimState` 0)\n      (set `self.Reloading` true)")
once("            (set `self.NextAttack` (+ _returnvalue (`self.FireRate`)))",
     """            (set `self.NextAttack` (+ _returnvalue (`self.FireRate`)))
            (set `self.HoldAnimState` 0)
            (set `self.CombatHoldUntil` (+ _returnvalue 0.32))""")
once("          (set `self.NextAttack` (+ _returnvalue 0.35))",
     """          (set `self.NextAttack` (+ _returnvalue 0.35))
          (set `self.HoldAnimState` 0)
          (set `self.CombatHoldUntil` (+ _returnvalue 0.28))""")
once("  (bind _returnvalue_2 (`KismetMathLibrary.VSize` (`self.GetVelocity`)))",
     """  (bind _returnvalue_2 (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)))
  (bind _intent (> (`KismetMathLibrary.VSizeXY` (`CharacterMovementComponent.GetCurrentAcceleration` (`self.CharacterMovement`))) 0.01))""")
start = text.index("      (set `self.bRunning` (and")
end = text.index("      (bind _returnvalue_5 (`ControlRig.Find",start)
text = text[:start]+f"""      (set `self.bRunning` (and _intent (`KismetSystemLibrary.IsValid` _returnvalue_4) (`PlayerController.IsInputKeyDown` _returnvalue_4 (struct :`KeyName` LeftControl)) (not (`self.Aiming`))))
      (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`KismetMathLibrary.SelectFloat` (`self.AimWalkSpeed`) (`KismetMathLibrary.SelectFloat` (`self.RunSpeed`) (`self.WalkSpeed`) (`self.bRunning`)) (`self.Aiming`)))
      (bind _gait (`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` 4 (`KismetMathLibrary.SelectInt` 3 2 (`self.bRunning`)) (`self.Aiming`)) 1 (and _intent (> _returnvalue_2 10.0))))
      (if (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)) (not (`self.Reloading`)) (not (`self.Equipping`)) (>= _returnvalue (`self.CombatHoldUntil`)) (or (!= (`self.HoldAnimState`) _gait) (not (`AnimInstance.IsAnyMontagePlaying` {anim}))))
        (set `self.HoldAnimState` _gait)
        (if (> (`self.WeaponSlot`) 2)
          {rifle}
          (else {pistol})))
""" + text[end:]
once("(`self.LeftHandIK`) 0.0 (and (> (`self.WeaponSlot`) 0) (not (`self.Holstered`)) (not (`self.Reloading`)))",
     "(`self.LeftHandIK`) 0.0 (and (> (`self.WeaponSlot`) 2) (not (`self.Holstered`)) (not (`self.Reloading`)) (not (`self.Equipping`)))")
once('(`SceneComponent.K2_GetComponentToWorld` (`self.Mesh`)) (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "LeftGrip")',
     '(`SceneComponent.GetSocketTransform` (`self.Mesh`) "hand_r" "RTS_World") (`SceneComponent.GetSocketLocation` (`self.GunMesh`) "SupportWrist")')

# The mesh pivot isn't a grip. Target the actual grip section and preserve
# the pistol animation's two-hand clasp. For long guns, the palm contacts
# LeftGrip; SupportWrist is the bone behind and to the left of that contact.
profiles = [
    ("M1911", (-5,0,5.2), (-5.5,-2,4), (16,0,3.1), None, (0,28,0)),
    ("Revolver", (-1,0,5.5), (-1.4,-2,4), (30.8,0,15.6), None, (0,0,0)),
    ("Shotgun", (-32,0,4), (1,0,5), (61,0,8.8), (-7,-5,3.4), (0,1,0)),
    ("Rifle", (-1,0,0.6), (31,0,8), (61.2,0,8.8), (23,-5,6.3), (0,0,0)),
]
def fit(i,profile):
    name, grip, support, muzzle, wrist, orientation = profile
    mesh = a.load_asset("/Game/Combat/Weapons/Meshes/SM_"+name)
    def socket(name, loc):
        s = mesh.find_socket(name)
        if not s:
            s = u.StaticMeshSocket(outer=mesh)
            s.set_editor_property("socket_name",name)
            mesh.add_socket(s)
        s.modify()
        s.set_editor_property("relative_location",u.Vector(*loc))
    mesh.modify()
    socket("Grip",grip)
    socket("LeftGrip",support)
    socket("Muzzle",muzzle)
    if wrist:
        socket("SupportWrist",wrist)
    assert a.save_loaded_asset(mesh,False)
    current = (0,8.5,2.9) if i<3 else (-16.6,11.9,8.0)
    q = u.Rotator(0,0,90).quaternion() * math.quat_inversed(u.Rotator(*current).quaternion()) * u.Rotator(*orientation).quaternion()
    r = math.quat_rotator(q)
    t = math.quat_rotate_vector(q,u.Vector(*grip)) * -1.0
    values = dict(GripX=t.x,GripY=t.y,GripZ=t.z,GripRoll=r.roll,GripPitch=r.pitch,GripYaw=r.yaw,
                  LeftGripX=support[0],LeftGripY=support[1],LeftGripZ=support[2],LeftHandIK=float(wrist is not None))
    start = text.index(f"      (if (== Slot {i})\n        (set `self.GripX`")
    block = text[start:text.index("))\n",start)+2]
    updated = block
    for key,value in values.items():
        updated,n = re.subn(r"\(set `self\."+key+r"` [-0-9.]+\)", f"(set `self.{key}` {round(float(value),4)})",updated)
        assert n==1,key
    once(block,updated)
    u.log("ARM7 fit "+name+" "+str(values))

for slot,profile in enumerate(profiles,1):
    fit(slot,profile)
assert text.count("(")==text.count(")")
(saved/"InPlaceSource.txt").write_text(text,encoding="utf8")
dsl.call_method("Write",(path,text,""))
check = read()
(saved/"InPlaceResult.txt").write_text(check,encoding="utf8")
for token in ("SupportWrist","Armed_Pistol_Walk","Armed_Rifle_Jog","StopSlotAnimation","GetCurrentAcceleration","IsAnyMontagePlaying","LeftControl","HandGrip_R"):
    assert token in check,token
assert u.BlueprintEditorLibrary.compile_blueprint(bp)
assert a.save_loaded_asset(bp,False)
u.log("ARM7 in-place character saved")
