"""Sample left hand after writing the current IK goal."""
import unreal as u

def log(msg):
    u.log("M7SC " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
hand = mesh.get_socket_location("hand_l")
local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), hand)
log("hand world=" + str(hand) + " comp=" + str(local))
rig = None
for obj in u.ObjectIterator(u.ControlRig):
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
        rig = obj
        break
hier = rig.get_hierarchy()
key = u.RigElementKey()
key.set_editor_property("type", u.RigElementType.CONTROL)
key.set_editor_property("name", "LeftHandGoal")
log("goal current=" + str(hier.get_global_transform(key, False)))
bkey = u.RigElementKey()
bkey.set_editor_property("type", u.RigElementType.BONE)
bkey.set_editor_property("name", "hand_l")
log("hand current=" + str(hier.get_global_transform(bkey, False)))
log("done")
