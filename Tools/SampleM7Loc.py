"""Sample player location and living/dead hostile state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7LOC no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7LOC char loc=" + str(char.get_actor_location()) + " hp=" + str(char.health) + " dead=" + str(char.dead) + " slot=" + str(char.weapon_slot))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for h in hostiles:
        mesh = h.get_editor_property("mesh")
        u.log("M7LOC hostile hp=" + str(h.health) + " dead=" + str(h.dead) + " ragdoll=" + str(h.get_editor_property("ragdoll")) + " sim=" + str(mesh.is_simulating_physics()) + " loc=" + str(h.get_actor_location()) + " mesh=" + str(mesh.get_world_location()) + " pelvis=" + str(mesh.get_socket_location("pelvis")))
    u.log("M7LOC done")
