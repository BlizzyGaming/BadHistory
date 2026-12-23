"""Spawn a CombatShot at a frozen civilian and report scale, trace, and damage."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7S2 no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    gun = char.gun_mesh
    muzzle = gun.get_socket_location("Muzzle")
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.dead]
    target = None
    other = None
    for p in peds:
        if p.get_name() == "BP_Pedestrian_C_0":
            target = p
        if p.get_name() == "BP_Pedestrian_C_15":
            other = p
    if target is None:
        peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
        target = peds[0]
        other = peds[1]
    chest = u.Vector(target.get_actor_location().x, target.get_actor_location().y, target.get_actor_location().z + 40.0)
    look = u.MathLibrary.find_look_at_rotation(muzzle, chest)
    pc.set_control_rotation(look)
    u.log("M7S2 target=" + target.get_name() + " hp=" + str(target.health) + " loc=" + str(target.get_actor_location()))
    u.log("M7S2 other=" + other.get_name() + " hp=" + str(other.health) + " loc=" + str(other.get_actor_location()))
    u.log("M7S2 muzzle=" + str(muzzle) + " look=" + str(look))

    def trace(start, end, label):
        hit = u.SystemLibrary.line_trace_single(
            world, start, end, u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [char], u.DrawDebugTrace.NONE, True
        )
        if hit is None:
            u.log("M7S2 " + label + " hit=None")
            return None
        tup = hit.to_tuple()
        u.log("M7S2 " + label + " hit=" + str(tup[0]) + " actor=" + str(tup[9]) + " dist=" + str(tup[3]) + " pt=" + str(tup[5]))
        return tup

    trace(muzzle, chest, "muzzle-to-chest")
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    cam_loc = cam.get_camera_location()
    cam_rot = cam.get_camera_rotation()
    cfwd = u.MathLibrary.get_forward_vector(cam_rot)
    cam_end = u.Vector(cam_loc.x + cfwd.x * 4500.0, cam_loc.y + cfwd.y * 4500.0, cam_loc.z + cfwd.z * 4500.0)
    trace(cam_loc, cam_end, "camtrace")
    muzzle_end = u.Vector(muzzle.x + cfwd.x * 4500.0, muzzle.y + cfwd.y * 4500.0, muzzle.z + cfwd.z * 4500.0)
    trace(muzzle, muzzle_end, "parallel")

    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    before = target.health
    other_before = other.health
    shot = None
    try:
        shot = world.spawn_actor(shot_cls, muzzle, look)
        u.log("M7S2 spawn_actor=" + str(shot))
    except Exception as exc:
        u.log("M7S2 spawn_actor fail " + repr(exc))
    if shot:
        try:
            shot.set_owner(char)
        except Exception as exc:
            u.log("M7S2 set_owner fail " + repr(exc))
        u.log(
            "M7S2 shot scale=" + str(shot.get_actor_scale3d())
            + " loc=" + str(shot.get_actor_location())
            + " rot=" + str(shot.get_actor_rotation())
            + " owner=" + str(shot.get_owner())
            + " fwd=" + str(shot.get_actor_forward_vector())
        )
        try:
            u.log(
                "M7S2 shot dmg=" + str(shot.shot_damage)
                + " impact=" + str(shot.impact_point)
                + " resolved=" + str(getattr(shot, "b_resolved", None))
                + " life=" + str(shot.life_left)
            )
        except Exception as exc:
            u.log("M7S2 shot props " + repr(exc))
    u.log(
        "M7S2 after spawn target hp=" + str(target.health)
        + " was=" + str(before)
        + " other hp=" + str(other.health)
        + " was=" + str(other_before)
    )
    shots = list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls))
    u.log("M7S2 shots=" + str(len(shots)))
