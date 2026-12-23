"""Force the possessed Silverline to a stop for exit testing."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
if not pawn or not pawn.get_class().get_name().startswith("BP_Silverline"):
    u.log("M7ST not in vehicle")
else:
    mesh = pawn.get_component_by_class(u.SkeletalMeshComponent)
    if mesh:
        mesh.set_physics_linear_velocity(u.Vector(0.0, 0.0, 0.0))
        mesh.set_physics_angular_velocity_in_degrees(u.Vector(0.0, 0.0, 0.0))
    try:
        pawn.get_editor_property("vehicle_movement_component").set_throttle_input(0.0)
        pawn.get_editor_property("vehicle_movement_component").set_brake_input(1.0)
        pawn.get_editor_property("vehicle_movement_component").set_handbrake_input(True)
    except Exception as exc:
        u.log("M7ST move err " + repr(exc))
    u.log("M7ST speed=" + str(round(pawn.get_velocity().length(), 1)))
