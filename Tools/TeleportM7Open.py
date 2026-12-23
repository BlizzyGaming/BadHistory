"""Move the player to open pavement so hold cameras are not crushed by walls."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
u.log("M7TP before=" + str(pawn.get_actor_location()) + " rot=" + str(pawn.get_actor_rotation()))
pawn.set_actor_location(u.Vector(-1600.0, -3000.0, 120.0), False, True)
pawn.set_actor_rotation(u.Rotator(0.0, 0.0, 0.0), False)
pc.set_control_rotation(u.Rotator(0.0, -8.0, 180.0))
u.log("M7TP after=" + str(pawn.get_actor_location()))
