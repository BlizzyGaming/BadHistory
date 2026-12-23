"""Inject a large look-up pulse so repeated calls can reach the pitch clamp."""
import unreal as u

def log(msg):
    u.log("PULSE " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
log("before=" + str(arm.get_editor_property("relative_rotation")))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
for _ in range(12):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(20.0, 0.0, 0.0), [], [])
log("pulsed")
