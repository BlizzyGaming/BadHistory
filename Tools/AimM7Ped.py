"""Aim the camera at the remaining clustered civilian chest."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7A no world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    target = None
    for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
        if p.get_name() == "BP_Pedestrian_C_1" and not p.dead:
            target = p
            break
    if target is None:
        u.log("M7A missing target")
    else:
        chest = u.Vector(target.get_actor_location().x, target.get_actor_location().y, target.get_actor_location().z + 42.0)
        cam = u.GameplayStatics.get_player_camera_manager(world, 0)
        look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest)
        pc.set_control_rotation(look)
        u.log("M7A target hp=" + str(target.health) + " loc=" + str(target.get_actor_location()) + " weapon=" + str(char.weapon_name))
