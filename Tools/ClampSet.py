"""Force spring-arm pitch past the limits, then inject look to confirm clamping."""
import unreal as u

def log(msg):
    u.log("CLAMPSET " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
# Rotator constructor in this build is roll, pitch, yaw.
arm.set_relative_rotation(u.Rotator(0.0, -50.0, 0.0), False, False)
log("forced=" + str(arm.get_editor_property("relative_rotation")))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
subsystem.inject_input_vector_for_action(pitch, u.Vector(1.0, 0.0, 0.0), [], [])
log("injected look-up")
