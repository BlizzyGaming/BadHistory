"""Sample live CombatShot start, trace end, impact, and hit state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
gun = char.gun_mesh
u.log("M7ST muzzle=" + str(gun.get_socket_location("Muzzle") if gun else None) + " slot=" + str(char.weapon_slot) + " ammo=" + str(char.loaded_ammo))
cam = u.GameplayStatics.get_player_camera_manager(world, 0)
u.log("M7ST cam=" + str(cam.get_camera_location()) + " rot=" + str(cam.get_camera_rotation()))
shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
shots = list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls))
u.log("M7ST shots=" + str(len(shots)))
for s in shots[:8]:
    u.log(
        "M7ST "
        + s.get_name()
        + " loc="
        + str(s.get_actor_location())
        + " end="
        + str(s.trace_end)
        + " impact="
        + str(s.impact_point)
        + " range="
        + str(s.shot_range)
        + " dmg="
        + str(s.shot_damage)
        + " life="
        + str(s.life_left)
        + " fwd="
        + str(s.get_actor_forward_vector())
    )
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    dist = (p.get_actor_location() - char.get_actor_location()).length()
    if dist < 700.0:
        u.log("M7ST " + p.get_name() + " hp=" + str(p.health) + " wounds=" + str(p.wound_count) + " loc=" + str(p.get_actor_location()))
