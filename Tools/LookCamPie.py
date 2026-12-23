"""Add vehicle look mappings, inject pitch/yaw, and screenshot the chase camera."""
import unreal as u

def log(msg):
    u.log("CAMLOOK " + str(msg)[:1200])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))

subsystem = u.get_local_player_subsystem(pc, u.EnhancedInputLocalPlayerSubsystem)
log("subsystem=" + str(subsystem))
default_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")
mouse_imc = u.load_asset("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
if not subsystem.has_mapping_context(default_imc):
    try:
        subsystem.add_mapping_context(default_imc, 10)
    except Exception:
        subsystem.add_mapping_context(default_imc, 10, u.ModifyContextOptions())
if not subsystem.has_mapping_context(mouse_imc):
    try:
        subsystem.add_mapping_context(mouse_imc, 10)
    except Exception:
        subsystem.add_mapping_context(mouse_imc, 10, u.ModifyContextOptions())
log("has default=" + str(subsystem.has_mapping_context(default_imc)) + " mouse=" + str(subsystem.has_mapping_context(mouse_imc)))

arm = pawn.get_editor_property("back_spring_arm")
log("arm before=" + str(arm.get_editor_property("relative_rotation")))
cam = pc.player_camera_manager
log("cam before loc=" + str(cam.get_camera_location()) + " rot=" + str(cam.get_camera_rotation()))

pitch = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")
yaw = u.load_asset("/Game/VehicleTemplate/Input/Actions/IA_LookAround")
try:
    subsystem.inject_input_vector_for_action(pitch, u.Vector(18.0, 0.0, 0.0), [], [])
    log("injected pitch 18")
except Exception as exc:
    log("inject pitch FAIL " + repr(exc))
    try:
        subsystem.inject_input_for_action(pitch, u.InputActionValue(), [], [])
    except Exception as exc2:
        log("inject pitch2 FAIL " + repr(exc2))

try:
    subsystem.start_continuous_input_injection_for_action(pitch, u.Vector(12.0, 0.0, 0.0), [], [])
    log("continuous pitch started")
except Exception as exc:
    log("continuous pitch FAIL " + repr(exc))

log("arm after inject=" + str(arm.get_editor_property("relative_rotation")))
log("done")
