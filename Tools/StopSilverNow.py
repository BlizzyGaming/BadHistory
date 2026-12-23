"""Zero Silverline velocity so an exit attempt can be made."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
if not pawn or not pawn.get_class().get_name().startswith("BP_Silverline"):
    u.log("M7SN not driving")
else:
    move = pawn.get_editor_property("vehicle_movement_component")
    move.set_throttle_input(0.0)
    move.set_brake_input(1.0)
    move.set_handbrake_input(True)
    try:
        mesh = pawn.get_editor_property("mesh")
        mesh.set_physics_linear_velocity(u.Vector(0.0, 0.0, 0.0), False, "None")
        mesh.set_physics_angular_velocity_in_degrees(u.Vector(0.0, 0.0, 0.0), False, "None")
    except Exception as exc:
        u.log("M7SN vel err " + repr(exc))
    u.log("M7SN speed=" + str(round(pawn.get_velocity().length(), 1)) + " loc=" + str(pawn.get_actor_location()))
u.log("M7SN done")
