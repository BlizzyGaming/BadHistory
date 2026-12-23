"""Write the current LeftHandGoal transform and keep scale at 1."""
import unreal as u

def log(msg):
    u.log("M7TC " + str(msg))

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
log("target local=" + str(local) + " hand=" + str(hand))
rig.set_variable_from_string("LeftHandWeight", "1.0")
hier = rig.get_hierarchy()
key = u.RigElementKey()
key.set_editor_property("type", u.RigElementType.CONTROL)
key.set_editor_property("name", "LeftHandGoal")
xf = u.Transform()
xf.set_editor_property("translation", local)
xf.set_editor_property("scale3d", u.Vector(1.0, 1.0, 1.0))
try:
    hier.set_global_transform(key, xf, False)
    log("set current ok")
except Exception as exc:
    log("set current fail " + repr(exc)[:140])
    hier.set_global_transform(key, xf)
    log("set noflag")
log("current goal=" + str(hier.get_global_transform(key, False)))
log("done")
