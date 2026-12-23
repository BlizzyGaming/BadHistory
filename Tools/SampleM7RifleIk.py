"""Equip the rifle and sample left-hand reach."""
import unreal as u

STATE = {"n": 0, "handle": None}

def log(msg):
    u.log("M7RI " + str(msg))

def sample():
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    gun = pawn.get_editor_property("gun_mesh")
    left = gun.get_socket_location("LeftGrip")
    hand = mesh.get_socket_location("hand_l")
    shoulder = mesh.get_socket_location("upperarm_l")
    elbow = mesh.get_socket_location("lowerarm_l")
    grip = gun.get_socket_location("Grip")
    arm = (elbow - shoulder).length() + (hand - elbow).length()
    log("slot=" + str(pawn.get_editor_property("weapon_slot")) + " left-to-hand=" + str(round((left - hand).length(), 2)) + " shoulder-to-left=" + str(round((left - shoulder).length(), 2)) + " arm=" + str(round(arm, 2)) + " grip-to-left=" + str(round((left - grip).length(), 2)) + " grip-to-hand=" + str(round((hand - grip).length(), 2)))
    found = u.ControlRig.find_control_rigs_from_reference(mesh, u.ControlRigAssetStrongReference())
    if found:
        log("weight=" + str(found[0].get_variable_as_string("LeftHandWeight")))
    log("done")

def on_tick(_dt):
    STATE["n"] += 1
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world:
        return
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    if STATE["n"] == 2:
        pawn.call_method("SelectWeapon", (4,))
    if STATE["n"] == 14:
        sample()
        if STATE["handle"] is not None:
            try:
                u.unregister_slate_post_tick_callback(STATE["handle"])
            except Exception:
                pass
            STATE["handle"] = None

STATE["handle"] = u.register_slate_post_tick_callback(on_tick)
log("armed")
