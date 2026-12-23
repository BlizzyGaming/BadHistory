"""Inspect PBIK effector wiring and compare mesh vs rig hand space."""
import unreal as u

def log(msg):
    u.log("M7PB " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    mesh = pawn.get_editor_property("mesh")
    hand = mesh.get_socket_location("hand_l")
    local = u.MathLibrary.inverse_transform_location(mesh.get_world_transform(), hand)
    log("mesh hand_l world=" + str(hand) + " comp=" + str(local))
    log("mesh xf=" + str(mesh.get_world_transform()))

# Stop? keep pie; asset load may fail
rigbp = u.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
log("rigbp=" + str(rigbp))
if rigbp:
    ctrl = rigbp.get_controller()
    graph = ctrl.get_graph()
    for n in graph.get_nodes():
        if n.get_name() in ("PBIK", "LeftHandIKSimple", "LeftHandIK", "DebugHandL", "GetLeftHandGoal3"):
            log("node " + n.get_name())
            for p in n.get_pins():
                srcs = []
                outs = []
                try:
                    for lp in p.get_linked_source_pins():
                        srcs.append(lp.get_pin_path())
                except Exception:
                    pass
                try:
                    for lp in p.get_linked_target_pins():
                        outs.append(lp.get_pin_path())
                except Exception:
                    pass
                if srcs or outs or p.get_name() in ("ExecutePin", "Effectors", "Weight", "BoneA", "Effector"):
                    log("  " + p.get_name() + " in=" + ",".join(srcs) + " out=" + ",".join(outs) + " def=" + str(p.get_default_value())[:80])
log("done")
