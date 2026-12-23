"""Inject vehicle throttle for several frames worth of input."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
throttle = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_Throttle")
for _ in range(40):
    subsystem.inject_input_vector_for_action(throttle, u.Vector(1.0, 0.0, 0.0), [], [])
u.log("M7IT speed=" + str(round(pawn.get_velocity().length(), 1)) + " loc=" + str(pawn.get_actor_location()))
u.log("M7IT done")
