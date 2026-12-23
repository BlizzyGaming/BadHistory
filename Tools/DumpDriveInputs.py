"""Dump Silverline throttle, brake, and speed."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.log("M7DI pawn=" + str(pawn.get_class().get_name() if pawn else None) + " speed=" + str(round(pawn.get_velocity().length(), 1) if pawn else None) + " loc=" + str(pawn.get_actor_location() if pawn else None))
if pawn and pawn.get_class().get_name().startswith("BP_Silverline"):
    move = pawn.get_editor_property("vehicle_movement_component")
    for name in ["throttle_input", "brake_input", "steering_input"]:
        try:
            u.log("M7DI " + name + "=" + str(move.get_editor_property(name)))
        except Exception as exc:
            u.log("M7DI " + name + " err " + repr(exc))
u.log("M7DI done")
