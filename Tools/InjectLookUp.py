"""Inject positive vehicle pitch for an immediate screenshot."""
import unreal as u

def log(msg):
    u.log("CAMUP " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
for _ in range(24):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(10.0, 0.0, 0.0), [], [])
arm = pawn.get_editor_property("back_spring_arm")
log("injected up arm=" + str(arm.get_editor_property("relative_rotation")))
log("done")
