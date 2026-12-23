"""Resample shotgun left-hand IK after the Blueprint driver has settled."""
import unreal as u

def log(msg):
    u.log("M7SN " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
if pawn.get_editor_property("weapon_slot") != 3:
    pawn.call_method("SelectWeapon", (3,))
mesh = pawn.get_editor_property("mesh")
gun = pawn.get_editor_property("gun_mesh")
log("slot=" + str(pawn.get_editor_property("weapon_slot")) + " aiming=" + str(pawn.get_editor_property("aiming")))
log("Grip-to-HandGrip_R=" + str((gun.get_socket_location("Grip") - mesh.get_socket_location("HandGrip_R")).length()))
log("LeftGrip-to-hand_l=" + str((gun.get_socket_location("LeftGrip") - mesh.get_socket_location("hand_l")).length()))
log("hand_l=" + str(mesh.get_socket_location("hand_l")) + " LeftGrip=" + str(gun.get_socket_location("LeftGrip")))
rig = None
for obj in u.ObjectIterator(u.ControlRig):
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
        rig = obj
        break
if rig:
    log("weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
    hier = rig.get_hierarchy()
    key = u.RigElementKey()
    key.set_editor_property("type", u.RigElementType.CONTROL)
    key.set_editor_property("name", "LeftHandGoal")
    log("goal current=" + str(hier.get_global_transform(key, False)))
    local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), gun.get_socket_location("LeftGrip"))
    log("LeftGrip comp=" + str(local))
log("done")
