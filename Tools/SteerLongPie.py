"""Hold throttle and steer longer, then sample yaw."""
import unreal as u

def log(msg):
    u.log("STEERL " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.SystemLibrary.execute_console_command(world, "Input.-key S true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key W true", None)
u.SystemLibrary.execute_console_command(world, "Input.+key A true", None)
log("start yaw=" + str(round(pawn.get_actor_rotation().yaw, 2)) + " loc=" + str(pawn.get_actor_location()))
move = pawn.get_editor_property("vehicle_movement_component")
log("move methods=" + ",".join([n for n in dir(move) if "steer" in n.lower() or "throttle" in n.lower() or "brake" in n.lower()][:30]))
