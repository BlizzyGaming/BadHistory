"""Read current, not initial, Control Rig transforms for the left hand and goal."""
import unreal as u

def log(msg):
    u.log("M7RC " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
mesh = pawn.get_editor_property("mesh")
hand = mesh.get_socket_location("hand_l")
local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), hand)
log("mesh comp hand_l=" + str(local))
rig = None
for obj in u.ObjectIterator(u.ControlRig):
    if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
        rig = obj
        break
hier = rig.get_hierarchy()
for name, typ in [("hand_l", u.RigElementType.BONE), ("LeftHandGoal", u.RigElementType.CONTROL), ("upperarm_l", u.RigElementType.BONE)]:
    key = u.RigElementKey()
    key.set_editor_property("type", typ)
    key.set_editor_property("name", name)
    for initial in (False, True):
        try:
            log(name + " initial=" + str(initial) + " " + str(hier.get_global_transform(key, initial)))
        except Exception as exc:
            log(name + " initial=" + str(initial) + " fail " + repr(exc)[:100])
            try:
                log(name + " noflag " + str(hier.get_global_transform(key)))
            except Exception as exc2:
                log(name + " noflag fail " + repr(exc2)[:100])
log("weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
log("done")
