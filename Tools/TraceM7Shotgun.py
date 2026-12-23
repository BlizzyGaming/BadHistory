"""Trace from the shotgun muzzle to the placed civilian and log the hit."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
gun = char.gun_mesh
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
target = None
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    if p.get_name() == "BP_Pedestrian_C_1":
        target = p
        break
muzzle = gun.get_socket_location("Muzzle")
chest = target.get_actor_location() + u.Vector(0, 0, 42)
u.log("M7TR muzzle=" + str(muzzle) + " chest=" + str(chest) + " dist=" + str((chest - muzzle).length()))
u.log("M7TR gun loc=" + str(gun.get_world_location()) + " fwd=" + str(gun.get_forward_vector()))
hit = u.SystemLibrary.line_trace_single(world, muzzle, chest, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
if hit:
    try:
        t = hit.to_tuple()
        u.log("M7TR hit actor=" + str(t[9] if len(t) > 9 else t) + " loc=" + str(t[4] if len(t) > 4 else ""))
    except Exception as exc:
        u.log("M7TR hit " + str(hit) + " parse " + repr(exc))
else:
    u.log("M7TR no hit")
cam = u.GameplayStatics.get_player_camera_manager(world, 0)
cam_start = cam.get_camera_location()
cam_end = cam_start + cam.get_camera_rotation().get_forward_vector() * 1800.0
hit2 = u.SystemLibrary.line_trace_single(world, cam_start, cam_end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
if hit2:
    try:
        t = hit2.to_tuple()
        u.log("M7TR cam actor=" + str(t[9] if len(t) > 9 else t) + " loc=" + str(t[4] if len(t) > 4 else ""))
    except Exception as exc:
        u.log("M7TR cam hit " + str(hit2) + " parse " + repr(exc))
else:
    u.log("M7TR cam no hit")
