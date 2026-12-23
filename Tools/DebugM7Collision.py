"""Check whether firearm traces can hit civilians, hostiles, and the player."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7C no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.dead]
    target = None
    for p in peds:
        if p.get_name() == "BP_Pedestrian_C_0":
            target = p
            break
    if target is None:
        target = peds[0]
    hosts = list(u.GameplayStatics.get_all_actors_of_class(world, host_cls))

    def dump_comp(label, comp):
        if not comp:
            u.log("M7C " + label + " missing")
            return
        try:
            enabled = comp.get_collision_enabled()
        except Exception as exc:
            enabled = "err " + repr(exc)
        try:
            profile = comp.get_collision_profile_name()
        except Exception as exc:
            profile = "err " + repr(exc)
        responses = []
        for ch_name in ("ECC_VISIBILITY", "ECC_CAMERA", "ECC_PAWN", "ECC_WORLD_STATIC", "ECC_WORLD_DYNAMIC"):
            try:
                ch = getattr(u.CollisionChannel, ch_name)
                responses.append(ch_name + "=" + str(comp.get_collision_response_to_channel(ch)))
            except Exception as exc:
                responses.append(ch_name + "=err")
        u.log("M7C " + label + " enabled=" + str(enabled) + " profile=" + str(profile) + " " + " ".join(responses))

    dump_comp("player.capsule", char.capsule_component)
    dump_comp("player.mesh", char.mesh)
    dump_comp("ped.capsule", target.capsule_component)
    dump_comp("ped.mesh", target.mesh)
    if hosts:
        dump_comp("host.capsule", hosts[0].capsule_component)
        dump_comp("host.mesh", hosts[0].mesh)

    gun = char.gun_mesh
    muzzle = gun.get_socket_location("Muzzle")
    chest = u.Vector(target.get_actor_location().x, target.get_actor_location().y, target.get_actor_location().z + 40.0)
    look = u.MathLibrary.find_look_at_rotation(muzzle, chest)
    pc.set_control_rotation(look)
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    u.log("M7C camrot=" + str(cam.get_camera_rotation()) + " control=" + str(pc.get_control_rotation()) + " look=" + str(look))
    u.log("M7C muzzle=" + str(muzzle) + " chest=" + str(chest) + " pedloc=" + str(target.get_actor_location()))

    channels = []
    for name in ("TRACE_TYPE_QUERY1", "TRACE_TYPE_QUERY2", "ECC_VISIBILITY", "ECC_CAMERA"):
        if hasattr(u.TraceTypeQuery, name):
            channels.append((name, getattr(u.TraceTypeQuery, name)))
    for name, ch in channels:
        hit = u.SystemLibrary.line_trace_single(world, muzzle, chest, ch, False, [char], u.DrawDebugTrace.NONE, True)
        if hit is None:
            u.log("M7C trace " + name + " None")
        else:
            tup = hit.to_tuple()
            u.log("M7C trace " + name + " hit=" + str(tup[0]) + " actor=" + str(tup[9]) + " dist=" + str(tup[3]))

    # Object-type trace against pawns and world
    try:
        objs = [u.ObjectTypeQuery.OBJECT_TYPE_QUERY1, u.ObjectTypeQuery.OBJECT_TYPE_QUERY2, u.ObjectTypeQuery.OBJECT_TYPE_QUERY3]
        hit = u.SystemLibrary.line_trace_single_for_objects(world, muzzle, chest, objs, False, [char], u.DrawDebugTrace.NONE, True)
        if hit is None:
            u.log("M7C objtrace None")
        else:
            tup = hit.to_tuple()
            u.log("M7C objtrace hit=" + str(tup[0]) + " actor=" + str(tup[9]) + " dist=" + str(tup[3]))
    except Exception as exc:
        u.log("M7C objtrace fail " + repr(exc))

    # Capsule sweep
    try:
        hit = u.SystemLibrary.sphere_trace_single(
            world, muzzle, chest, 8.0, u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [char], u.DrawDebugTrace.NONE, True
        )
        if hit is None:
            u.log("M7C sphere None")
        else:
            tup = hit.to_tuple()
            u.log("M7C sphere hit=" + str(tup[0]) + " actor=" + str(tup[9]) + " dist=" + str(tup[3]))
    except Exception as exc:
        u.log("M7C sphere fail " + repr(exc))
