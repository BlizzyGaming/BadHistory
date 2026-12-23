"""Trace from the current muzzle to the last recorded camera hit point."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
gun = char.gun_mesh
muzzle = gun.get_socket_location("Muzzle")
impact = u.Vector(-1371.665179, -2942.0, 143.260751)
u.log("M7MI muzzle=" + str(muzzle) + " impact=" + str(impact))
for label, start, end in (
    ("muzzle_to_impact", muzzle, impact),
    ("muzzle_to_chest", muzzle, u.Vector(-1336.665179, -2942.0, 146.15)),
    ("cam_to_impact", u.GameplayStatics.get_player_camera_manager(world, 0).get_camera_location(), impact),
):
    hit = u.SystemLibrary.line_trace_single(world, start, end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
    if hit:
        t = hit.to_tuple()
        u.log("M7MI " + label + " hit=" + str(t[9]) + " loc=" + str(t[4]) + " dist=" + str(t[3]))
    else:
        u.log("M7MI " + label + " none")
    hit1 = u.SystemLibrary.line_trace_single(world, start, end, u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [char], u.DrawDebugTrace.NONE, True)
    if hit1:
        t = hit1.to_tuple()
        u.log("M7MI " + label + " vis=" + str(t[9]) + " loc=" + str(t[4]))
    else:
        u.log("M7MI " + label + " vis none")
