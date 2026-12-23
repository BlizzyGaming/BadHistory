"""Sample steering after a longer hold, then keep injecting pitch toward the clamp."""
import unreal as u

def log(msg):
    u.log("STEERL2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
move = pawn.get_editor_property("vehicle_movement_component")
log("yaw=" + str(round(pawn.get_actor_rotation().yaw, 2)) + " speed=" + str(round((pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5, 1)) + " loc=" + str(pawn.get_actor_location()))
for name in ["get_steering_input", "get_throttle_input", "get_brake_input"]:
    if hasattr(move, name):
        try:
            log(name + "=" + str(getattr(move, name)()))
        except Exception as exc:
            log(name + " FAIL " + repr(exc))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
for _ in range(30):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(25.0, 0.0, 0.0), [], [])
arm = pawn.get_editor_property("back_spring_arm")
log("arm=" + str(arm.get_editor_property("relative_rotation")))
