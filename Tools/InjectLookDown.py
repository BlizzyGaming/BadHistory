"""Inject negative vehicle pitch and a large pitch to test the clamp."""
import unreal as u

def log(msg):
    u.log("CAMDOWN " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
arm = pawn.get_editor_property("back_spring_arm")
log("before=" + str(arm.get_editor_property("relative_rotation")))
for _ in range(30):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(-12.0, 0.0, 0.0), [], [])
log("injected down")
log("done")
