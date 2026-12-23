"""Dump player health and location after hostile combat."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7RS no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    u.log("M7RS pawn=" + str(pawn.get_class().get_name() if pawn else None) + " hp=" + str(getattr(char, "health", None)) + " dead=" + str(getattr(char, "dead", None)) + " loc=" + str(char.get_actor_location() if char else None) + " slot=" + str(getattr(char, "weapon_slot", None)) + " loaded=" + str(getattr(char, "loaded_ammo", None)))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for h in hostiles:
        u.log("M7RS hostile hp=" + str(h.health) + " dead=" + str(h.dead) + " armed=" + str(h.armed) + " ammo=" + str(h.loaded_ammo) + " speed=" + str(round(h.get_velocity().length(), 1)))
    u.log("M7RS done")
