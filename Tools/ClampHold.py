"""Keep LastLook fresh so pitch can reach the clamp without recentering."""
import unreal as u

def log(msg):
    u.log("CLAMPH " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
try:
    pawn.set_editor_property("last_look", u.GameplayStatics.get_time_seconds(world) + 30.0)
    log("last_look set")
except Exception as exc:
    log("last_look FAIL " + repr(exc))
    try:
        pawn.set_editor_property("look_delay", 60.0)
        log("look_delay set")
    except Exception as exc2:
        log("look_delay FAIL " + repr(exc2))
local_player = None
for obj in u.ObjectIterator(u.LocalPlayer):
    if "Default__" not in obj.get_path_name():
        local_player = obj
subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
for _ in range(12):
    subsystem.inject_input_vector_for_action(pitch, u.Vector(20.0, 0.0, 0.0), [], [])
arm = pawn.get_editor_property("back_spring_arm")
log("arm=" + str(arm.get_editor_property("relative_rotation")))
