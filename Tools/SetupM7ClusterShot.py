"""Place two civilians beside each other, freeze them, and aim at the left chest."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7CL no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    peds = [p for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls) if not p.dead]
    if not char or len(peds) < 2:
        u.log("M7CL missing actors")
    else:
        origin = char.get_actor_location()
        fwd = char.get_actor_forward_vector()
        right = char.get_actor_right_vector()
        a = peds[0]
        b = peds[1]
        loc_a = u.Vector(origin.x + fwd.x * 420.0 + right.x * -55.0, origin.y + fwd.y * 420.0 + right.y * -55.0, origin.z)
        loc_b = u.Vector(origin.x + fwd.x * 420.0 + right.x * 55.0, origin.y + fwd.y * 420.0 + right.y * 55.0, origin.z)
        for ped, loc in ((a, loc_a), (b, loc_b)):
            try:
                ped.character_movement.disable_movement()
            except Exception as exc:
                u.log("M7CL disable fail " + repr(exc))
            try:
                ctrl = ped.get_controller()
                if ctrl:
                    ctrl.stop_movement()
            except Exception as exc:
                u.log("M7CL stop fail " + repr(exc))
            ped.set_actor_location(loc, False, True)
        chest = u.Vector(a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z + 42.0)
        look = u.MathLibrary.find_look_at_rotation(char.gun_mesh.get_socket_location("Muzzle"), chest)
        pc.set_control_rotation(look)
        u.log("M7CL a=" + a.get_name() + " hp=" + str(a.health) + " loc=" + str(a.get_actor_location()))
        u.log("M7CL b=" + b.get_name() + " hp=" + str(b.health) + " loc=" + str(b.get_actor_location()))
        u.log("M7CL look=" + str(look))
