"""Clear leftover steering and apply brake on the possessed Silverline."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
if not pawn or not pawn.get_class().get_name().startswith("BP_Silverline"):
    u.log("M7BR not driving")
else:
    move = pawn.get_editor_property("vehicle_movement_component")
    move.set_steering_input(0.0)
    move.set_throttle_input(0.0)
    move.set_brake_input(1.0)
    u.log("M7BR speed=" + str(round(pawn.get_velocity().length(), 1)) + " steer=" + str(move.get_steering_input()) + " brake=" + str(move.get_brake_input()))
u.log("M7BR done")
