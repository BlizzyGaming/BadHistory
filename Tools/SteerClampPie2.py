"""Sample steering, inject a large pitch, then read the clamp on the next call."""
import unreal as u

def log(msg):
    u.log("STEER2 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
log("yaw=" + str(round(pawn.get_actor_rotation().yaw, 1)) + " speed=" + str(round((pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5, 1)))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
for _ in range(50):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(30.0, 0.0, 0.0), [], [])
    subsystem.inject_input_vector_for_action(pitch, u.Vector(-30.0, 0.0, 0.0), [], [])
# End on a large look-up so the clamp can be read immediately after.
for _ in range(50):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(30.0, 0.0, 0.0), [], [])
log("injected clamp")
