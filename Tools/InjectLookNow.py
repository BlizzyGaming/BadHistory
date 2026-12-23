"""Inject vehicle pitch and yaw, then leave sampling to the next call."""
import unreal as u

def log(msg):
    u.log("CAMINJ " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
yaw = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookAround")
arm = pawn.get_editor_property("back_spring_arm")
log("before=" + str(arm.get_editor_property("relative_rotation")))
for _ in range(20):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(10.0, 0.0, 0.0), [], [])
    subsystem.inject_input_vector_for_action(yaw, u.Vector(8.0, 0.0, 0.0), [], [])
log("injected")
log("done")
