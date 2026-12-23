"""Sample combat FX, muzzle distance, and civilian panic after a shot."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7FX no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    gun = char.gun_mesh
    muzzle = gun.get_socket_location("Muzzle") if gun else None
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    u.log("M7FX loaded=" + str(char.loaded_ammo) + " slot=" + str(char.weapon_slot) + " fx=" + str(len(fx)) + " muzzle=" + str(muzzle))
    for actor in fx:
        dist = (actor.get_actor_location() - muzzle).length() if muzzle else -1
        u.log("M7FX actor=" + str(actor.get_actor_location()) + " muzzle_dist=" + str(round(dist, 1)))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    codes = {}
    near = 0
    for p in peds:
        codes[p.reaction_code] = codes.get(p.reaction_code, 0) + 1
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        if dist < 2400:
            near += 1
            u.log("M7FX ped dist=" + str(round(dist, 1)) + " code=" + str(p.reaction_code) + " hp=" + str(p.health) + " dead=" + str(p.dead) + " speed=" + str(round(p.get_velocity().length(), 1)))
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    if directors:
        d = directors[0]
        u.log("M7FX danger kind=" + str(d.danger_kind) + " until=" + str(d.danger_until))
    u.log("M7FX near=" + str(near) + " codes=" + str(codes))
    u.log("M7FX done")
