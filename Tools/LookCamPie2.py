"""Resolve LocalPlayer, add vehicle look maps, inject pitch, screenshot."""
import unreal as u

def log(msg):
    u.log("CAMLOOK2 " + str(msg)[:1200])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))

gi = u.GameplayStatics.get_game_instance(world)
log("gi=" + str(gi))
local_player = None
for name in ["get_local_players", "local_players"]:
    try:
        attr = getattr(gi, name)
        players = attr() if callable(attr) else attr
        log(name + "=" + str(players))
        if players:
            local_player = players[0]
            break
    except Exception as exc:
        log(name + " FAIL " + repr(exc))

if local_player is None:
    try:
        local_player = world.get_first_local_player_from_controller()
        log("world local=" + str(local_player))
    except Exception as exc:
        log("world local FAIL " + repr(exc))

subsystem = u.get_local_player_subsystem(local_player, u.EnhancedInputLocalPlayerSubsystem)
log("subsystem=" + str(subsystem))
default_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
mouse_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
for imc in [default_imc, mouse_imc]:
    if not subsystem.has_mapping_context(imc):
        try:
            subsystem.add_mapping_context(imc, 10)
        except Exception:
            subsystem.add_mapping_context(imc, 10, u.ModifyContextOptions())
log("has default=" + str(subsystem.has_mapping_context(default_imc)) + " mouse=" + str(subsystem.has_mapping_context(mouse_imc)))

arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
log("arm before=" + str(arm.get_editor_property("relative_rotation")))
log("cam before=" + str(cam.get_camera_rotation()))

pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
try:
    subsystem.start_continuous_input_injection_for_action(pitch, u.Vector(15.0, 0.0, 0.0), [], [])
    log("continuous pitch 15")
except Exception as exc:
    log("continuous FAIL " + repr(exc))
    try:
        subsystem.inject_input_vector_for_action(pitch, u.Vector(15.0, 0.0, 0.0), [], [])
        log("inject pitch 15")
    except Exception as exc2:
        log("inject FAIL " + repr(exc2))
log("done")
