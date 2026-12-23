"""Apply Silverline throttle directly and list movement methods."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
if not pawn or not pawn.get_class().get_name().startswith("BP_Silverline"):
    u.log("M7TH not driving pawn=" + str(pawn.get_class().get_name() if pawn else None))
else:
    move = pawn.get_editor_property("vehicle_movement_component")
    methods = [n for n in dir(move) if "throttle" in n.lower() or "brake" in n.lower() or "steer" in n.lower()]
    u.log("M7TH methods=" + ",".join(methods[:40]))
    try:
        move.set_throttle_input(1.0)
        u.log("M7TH set_throttle_input 1")
    except Exception as exc:
        u.log("M7TH set_throttle err " + repr(exc))
    u.log("M7TH speed=" + str(round(pawn.get_velocity().length(), 1)) + " loc=" + str(pawn.get_actor_location()))
u.log("M7TH done")
