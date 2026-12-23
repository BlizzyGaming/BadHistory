"""Dump nearest pedestrian and hostile combat state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7N no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    origin = char.get_actor_location()
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    nearest = None
    best = 1e12
    damaged = 0
    dead = 0
    panic = 0
    for p in peds:
        dist = (p.get_actor_location() - origin).length()
        if p.health < 59.5:
            damaged += 1
        if p.dead:
            dead += 1
        if p.reaction_code >= 5:
            panic += 1
        if dist < best:
            best = dist
            nearest = p
    if nearest:
        u.log("M7N ped dist=" + str(round(best, 1)) + " hp=" + str(nearest.health) + " dead=" + str(nearest.dead) + " code=" + str(nearest.reaction_code) + " speed=" + str(round(nearest.get_velocity().length(), 1)))
    u.log("M7N peds damaged=" + str(damaged) + " dead=" + str(dead) + " panic=" + str(panic))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for h in hostiles:
        dist = (h.get_actor_location() - origin).length()
        u.log("M7N hostile dist=" + str(round(dist, 1)) + " hp=" + str(h.health) + " dead=" + str(h.dead) + " armed=" + str(h.armed) + " ammo=" + str(h.loaded_ammo) + " loc=" + str(h.get_actor_location()))
    u.log("M7N player hp=" + str(char.health) + " dead=" + str(char.dead) + " slot=" + str(char.weapon_slot))
    u.log("M7N done")
