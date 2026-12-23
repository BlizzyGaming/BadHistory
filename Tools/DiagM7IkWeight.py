"""Diagnose why live LeftHandWeight stays 0 while a firearm is equipped."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
u.log("M7IW slot=" + str(pawn.get_editor_property("weapon_slot")) + " holstered=" + str(pawn.get_editor_property("holstered")) + " reloading=" + str(pawn.get_editor_property("reloading")) + " ik=" + str(pawn.get_editor_property("left_hand_ik")))

rigs = []
for obj in u.ObjectIterator(u.ControlRig):
    path = obj.get_path_name()
    if "BP_ThirdPersonCharacter" in path or "CR_WeaponHold" in path:
        rigs.append(obj)
        weight = None
        try:
            weight = obj.get_variable_as_string("LeftHandWeight")
        except Exception as exc:
            weight = "fail " + repr(exc)[:80]
        u.log("M7IW rig " + path + " weight=" + str(weight))

u.log("M7IW rigcount=" + str(len(rigs)))

# Try the same lookup the character tick uses.
try:
    found = mesh.find_control_rigs_from_reference(u.ControlRigAssetStrongReference())
    u.log("M7IW find empty=" + str(found))
except Exception as exc:
    u.log("M7IW find empty fail " + repr(exc)[:160])

try:
    found = u.ControlRig.find_control_rigs_from_reference(mesh, u.ControlRigAssetStrongReference())
    u.log("M7IW ControlRig.find empty=" + str(found) + " len=" + str(len(found) if found else 0))
    if found:
        for item in found:
            u.log("M7IW found " + item.get_path_name() + " weight=" + str(item.get_variable_as_string("LeftHandWeight")))
            try:
                item.set_variable_from_string("LeftHandWeight", "1.0")
                u.log("M7IW set weight now=" + str(item.get_variable_as_string("LeftHandWeight")))
            except Exception as exc:
                u.log("M7IW set fail " + repr(exc)[:160])
except Exception as exc:
    u.log("M7IW ControlRig.find fail " + repr(exc)[:200])

u.log("M7IW done")
