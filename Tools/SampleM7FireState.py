"""Sample live fire state, weapon range, muzzle, and nearby targets."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
char = u.GameplayStatics.get_player_character(world, 0)
u.log(
    "M7FS slot=" + str(char.weapon_slot)
    + " ammo=" + str(char.loaded_ammo)
    + " range=" + str(char.weapon_range)
    + " dmg=" + str(char.weapon_damage)
    + " pellets=" + str(char.pellet_count)
    + " aiming=" + str(char.aiming)
    + " holstered=" + str(char.holstered)
    + " reloading=" + str(char.reloading)
    + " dead=" + str(char.dead)
)
gun = char.gun_mesh
if gun:
    u.log("M7FS gun=" + str(gun.static_mesh.get_name() if gun.static_mesh else None) + " muzzle=" + str(gun.get_socket_location("Muzzle")) + " loc=" + str(gun.get_world_location()))
else:
    u.log("M7FS gun missing")
shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
shots = list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls))
fxs = list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls))
u.log("M7FS shots=" + str(len(shots)) + " fx=" + str(len(fxs)))
for s in shots[:10]:
    u.log("M7FS shot " + s.get_name() + " loc=" + str(s.get_actor_location()) + " range=" + str(s.shot_range) + " dmg=" + str(s.shot_damage) + " impact=" + str(s.impact_point) + " life=" + str(s.life_left))
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    dist = (p.get_actor_location() - char.get_actor_location()).length()
    if dist < 900.0 or p.get_name() in ("BP_Pedestrian_C_0", "BP_Pedestrian_C_1"):
        u.log("M7FS " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " wounds=" + str(p.wound_count) + " dist=" + str(round(dist, 1)) + " loc=" + str(p.get_actor_location()))
cdo = u.get_default_object(shot_cls)
u.log("M7FS cdo range=" + str(cdo.shot_range) + " dmg=" + str(cdo.shot_damage) + " life=" + str(cdo.life_left))
