"""Sample throttle speed, then steer and clamp pitch."""
import unreal as u

def log(msg):
    u.log("HOLD2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
rot = pawn.get_actor_rotation()
log("speed=" + str(round(speed, 1)) + " yaw=" + str(round(rot.yaw, 1)) + " loc=" + str(pawn.get_actor_location()))
u.SystemLibrary.execute_console_command(world, "Input.+key D true", None)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
for _ in range(40):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(20.0, 0.0, 0.0), [], [])
log("held D and injected clamp pitch")
