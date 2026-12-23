"""Trace from the player muzzle toward a nearby civilian and spawn a test CombatShot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7D no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    gun = char.gun_mesh
    muzzle = gun.get_socket_location("Muzzle")
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    cam_loc = cam.get_camera_location()
    cam_rot = cam.get_camera_rotation()
    fwd = u.MathLibrary.get_forward_vector(cam_rot)
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.dead]
    peds.sort(key=lambda p: (p.get_actor_location() - char.get_actor_location()).length())
    target = peds[0]
    u.log("M7D muzzle=" + str(muzzle) + " cam=" + str(cam_loc) + " rot=" + str(cam_rot) + " fwd=" + str(fwd))
    u.log("M7D target=" + target.get_name() + " hp=" + str(target.health) + " loc=" + str(target.get_actor_location()))

    end = u.Vector(muzzle.x + fwd.x * 4500.0, muzzle.y + fwd.y * 4500.0, muzzle.z + fwd.z * 4500.0)
    hit = u.SystemLibrary.line_trace_single(
        world,
        muzzle,
        end,
        u.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False,
        [char],
        u.DrawDebugTrace.NONE,
        True,
    )
    # line_trace_single returns HitResult or tuple depending on version
    u.log("M7D trace raw=" + str(hit)[:500])
    try:
        blocking = hit.to_tuple() if hasattr(hit, "to_tuple") else None
        u.log("M7D tuple=" + str(blocking)[:500])
    except Exception as exc:
        u.log("M7D tuple fail " + str(exc))

    # Direct damage path check
    before = target.health
    target.apply_combat_damage(18.0, 2)
    u.log("M7D direct dmg before=" + str(before) + " after=" + str(target.health) + " wounds=" + str(target.wound_count))

    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    look = u.MathLibrary.find_look_at_rotation(muzzle, target.get_actor_location())
    xf = u.Transform(muzzle, look, u.Vector(1.0, 1.0, 1.0))
    shot = u.GameplayStatics.begin_deferred_actor_spawn_from_class(world, shot_cls, xf, u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, char)
    if shot:
        shot = u.GameplayStatics.finish_spawning_actor(shot, xf)
        u.log("M7D spawned shot=" + str(shot) + " owner=" + str(shot.get_owner()))
    else:
        # fallback spawn
        try:
            shot = world.spawn_actor(shot_cls, muzzle, look)
            if shot:
                shot.set_owner(char)
            u.log("M7D spawn_actor=" + str(shot))
        except Exception as exc:
            u.log("M7D spawn fail " + repr(exc))
    u.log("M7D target after shot hp=" + str(target.health))
    shots = u.GameplayStatics.get_all_actors_of_class(world, shot_cls)
    u.log("M7D shots now=" + str(len(list(shots))))
