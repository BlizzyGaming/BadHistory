"""Set LeftHandGoal to a reachable offset from the current left hand and sample."""
import unreal as u

def log(msg):
    u.log("M7TR " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
rig = None
for obj in u.ObjectIterator(u.ControlRig):
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
        rig = obj
        break
hand = mesh.get_socket_location("hand_l")
target = u.Vector(hand.x + 12.0, hand.y + 8.0, hand.z + 10.0)
local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), target)
log("hand=" + str(hand) + " target=" + str(target) + " local=" + str(local))
rig.set_variable_from_string("LeftHandWeight", "1.0")
hier = rig.get_hierarchy()
key = u.RigElementKey()
key.set_editor_property("type", u.RigElementType.CONTROL)
key.set_editor_property("name", "LeftHandGoal")
xf = u.Transform()
xf.set_editor_property("translation", local)
hier.set_global_transform(key, xf, True)
log("goal set")
log("done")
