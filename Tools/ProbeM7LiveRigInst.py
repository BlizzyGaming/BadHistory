"""Find the live Control Rig instance used by the player AnimBP."""
import unreal as u

def log(msg):
    u.log("M7LI " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
inst = mesh.get_anim_instance()

# Live ControlRig objects
count = 0
for obj in u.ObjectIterator(u.ControlRig):
    count += 1
    path = obj.get_path_name()
    if "WeaponHold" in path or "FootIK" in path or "ABP_Unarmed" in path or "ThirdPerson" in path or "CharacterMesh" in path:
        log("live " + path + " class=" + obj.get_class().get_name())
        log("  methods=" + ",".join([n for n in dir(obj) if "control" in n.lower() or "variable" in n.lower()][:40]))
log("controlrig count=" + str(count))

bp = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
if not bp:
    bp = u.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
log("bp=" + str(bp))
if bp:
    for meth in ["get_debugged_control_rig", "create_control_rig", "get_control_rig_class"]:
        try:
            val = getattr(bp, meth)()
            log(meth + "=" + str(val))
        except Exception as exc:
            log(meth + " fail " + repr(exc)[:140])

# Anim instance properties
if inst:
    for prop in ["control_rig", "control_rigs"]:
        try:
            log("inst." + prop + "=" + str(inst.get_editor_property(prop)))
        except Exception as exc:
            log("inst." + prop + " fail " + repr(exc)[:80])
    log("inst dir rig=" + ",".join([n for n in dir(inst) if not n.startswith("_") and ("rig" in n.lower() or "node" in n.lower() or "control" in n.lower())][:40]))

# Try ControlRigBlueprintGeneratedClass CDO? 
try:
    cls = u.load_class(None, "/Game/Combat/Rigs/CR_WeaponHold.CR_WeaponHold_C")
    log("cls=" + str(cls))
    cdo = u.get_default_object(cls)
    log("cdo=" + str(cdo) + " class=" + cdo.get_class().get_name())
    log("cdo methods=" + ",".join([n for n in dir(cdo) if "control" in n.lower() or "variable" in n.lower()][:40]))
    for name in ["left_hand_weight", "LeftHandWeight"]:
        try:
            log("cdo." + name + "=" + str(cdo.get_editor_property(name)))
        except Exception as exc:
            log("cdo." + name + " fail " + repr(exc)[:80])
except Exception as exc:
    log("cls fail " + repr(exc)[:120])

log("done")
