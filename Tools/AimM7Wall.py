"""Aim at the first solid world hit ahead of the player."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
start = char.get_actor_location() + u.Vector(0, 0, 60)
end = start + char.get_actor_forward_vector() * 2500.0
hit = u.SystemLibrary.line_trace_single(world, start, end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
if hit:
    loc = hit.to_tuple()[4] if hasattr(hit, "to_tuple") else None
    u.log("M7WL hit=" + str(hit))
else:
    u.log("M7WL no hit")
# Aim slightly toward the casino facade by looking along current forward with a small pitch.
look = u.Rotator(0.0, -2.0, char.get_actor_rotation().yaw)
pc.set_control_rotation(look)
u.log("M7WL aimed yaw=" + str(char.get_actor_rotation().yaw))
