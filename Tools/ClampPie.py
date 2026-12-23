"""Continuously inject look-up pitch to test the clamp."""
import unreal as u

def log(msg):
    u.log("CLAMP " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
val = u.InputActionValue(25.0, 0.0, 0.0)
try:
    subsystem.start_continuous_input_injection_for_action(pitch, val, [], [])
    log("continuous started")
except Exception as exc:
    log("continuous FAIL " + repr(exc))
arm = pawn.get_editor_property("back_spring_arm")
log("arm now=" + str(arm.get_editor_property("relative_rotation")))
