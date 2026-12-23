"""Place one living civilian in open space ahead of the player and aim at the chest."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
target = None
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    if p.get_name() == "BP_Pedestrian_C_1" and not p.dead:
        target = p
        break
if target is None:
    for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
        if not p.dead:
            target = p
            break
if not target:
    u.log("M7PT missing target")
else:
    origin = char.get_actor_location()
    fwd = char.get_actor_forward_vector()
    loc = u.Vector(origin.x + fwd.x * 380.0, origin.y + fwd.y * 380.0, origin.z)
    try:
        target.character_movement.disable_movement()
    except Exception as exc:
        u.log("M7PT disable fail " + repr(exc))
    target.set_actor_location(loc, False, True)
    chest = u.Vector(loc.x, loc.y, loc.z + 42.0)
    cam = u.GameplayStatics.get_player_camera_manager(world, 0)
    look = u.MathLibrary.find_look_at_rotation(cam.get_camera_location(), chest)
    pc.set_control_rotation(look)
    u.log("M7PT " + target.get_name() + " hp=" + str(target.health) + " loc=" + str(target.get_actor_location()) + " slot=" + str(char.weapon_slot))
