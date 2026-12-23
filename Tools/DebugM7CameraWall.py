"""Confirm camera-channel traces hit walls and nearby clustered civilians."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7W no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    gun = char.gun_mesh
    muzzle = gun.get_socket_location("Muzzle")
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    cam_loc = cam.get_camera_location()
    cam_rot = cam.get_camera_rotation()
    fwd = u.MathLibrary.get_forward_vector(cam_rot)
    cam_end = u.Vector(cam_loc.x + fwd.x * 4500.0, cam_loc.y + fwd.y * 4500.0, cam_loc.z + fwd.z * 4500.0)
    muz_end = u.Vector(muzzle.x + fwd.x * 4500.0, muzzle.y + fwd.y * 4500.0, muzzle.z + fwd.z * 4500.0)

    def trace(start, end, ch, label):
        hit = u.SystemLibrary.line_trace_single(world, start, end, ch, False, [char], u.DrawDebugTrace.NONE, True)
        if hit is None:
            u.log("M7W " + label + " None")
            return
        tup = hit.to_tuple()
        u.log("M7W " + label + " hit=" + str(tup[0]) + " actor=" + str(tup[9]) + " dist=" + str(tup[3]) + " pt=" + str(tup[5]))

    trace(cam_loc, cam_end, u.TraceTypeQuery.TRACE_TYPE_QUERY1, "cam vis")
    trace(cam_loc, cam_end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, "cam camera")
    trace(muzzle, muz_end, u.TraceTypeQuery.TRACE_TYPE_QUERY1, "muz vis")
    trace(muzzle, muz_end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, "muz camera")
