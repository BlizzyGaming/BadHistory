"""Clear a stuck F key and Silverline interaction hold."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.SystemLibrary.execute_console_command(world, "Input.+key F false", None)
down = None
try:
    down = pc.is_input_key_down(u.Key("F"))
except Exception as exc:
    down = repr(exc)
u.log("M7CF fdown=" + str(down) + " held=" + str(getattr(pawn, "interaction_held", None)))
try:
    pawn.set_editor_property("interaction_held", False)
    u.log("M7CF cleared held=" + str(pawn.get_editor_property("interaction_held")))
except Exception as exc:
    u.log("M7CF clear err " + repr(exc))
