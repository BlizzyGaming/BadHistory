"""Trace camera and muzzle toward the clustered civilians."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
gun = char.gun_mesh
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
targets = []
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    if p.get_name() in ("BP_Pedestrian_C_2", "BP_Pedestrian_C_14"):
        targets.append(p)
        u.log("M7TC " + p.get_name() + " hp=" + str(p.health) + " loc=" + str(p.get_actor_location()) + " dead=" + str(p.dead))
muzzle = gun.get_socket_location("Muzzle")
u.log("M7TC muzzle=" + str(muzzle) + " gunfwd=" + str(gun.get_forward_vector()) + " slot=" + str(char.weapon_slot) + " aiming=" + str(char.aiming))
cam = u.GameplayStatics.get_player_camera_manager(world, 0)
cam_start = cam.get_camera_location()
cam_end = cam_start + cam.get_camera_rotation().get_forward_vector() * 1800.0
u.log("M7TC cam=" + str(cam_start) + " rot=" + str(cam.get_camera_rotation()))
hit = u.SystemLibrary.line_trace_single(world, cam_start, cam_end, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
if hit:
    t = hit.to_tuple()
    u.log("M7TC cam hit=" + str(t[9]) + " loc=" + str(t[4]) + " dist=" + str(t[3]))
else:
    u.log("M7TC cam no hit")
for p in targets:
    chest = p.get_actor_location() + u.Vector(0, 0, 42)
    hit2 = u.SystemLibrary.line_trace_single(world, muzzle, chest, u.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [char], u.DrawDebugTrace.NONE, True)
    if hit2:
        t = hit2.to_tuple()
        u.log("M7TC muzzle->" + p.get_name() + " hit=" + str(t[9]) + " loc=" + str(t[4]))
    else:
        u.log("M7TC muzzle->" + p.get_name() + " no hit")
