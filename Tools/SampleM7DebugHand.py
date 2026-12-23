"""Sample live hand_l height to see whether the debug Control Rig offset applied."""
import unreal as u

def log(msg):
    u.log("M7SH " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
log("world=" + str(bool(world)))
if world:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    log("hand_l=" + str(mesh.get_socket_location("hand_l")))
    log("hand_r=" + str(mesh.get_socket_location("hand_r")))
    log("slot=" + str(pawn.get_editor_property("weapon_slot")))
    rig = None
    for obj in u.ObjectIterator(u.ControlRig):
        if "BP_ThirdPersonCharacter_C_0.CharacterMesh0.CR_WeaponHold_C_0" in obj.get_path_name():
            rig = obj
            break
    log("rig=" + str(rig.get_class().get_name() if rig else None))
    if rig:
        log("weight=" + str(rig.get_variable_as_string("LeftHandWeight")))
log("done")
