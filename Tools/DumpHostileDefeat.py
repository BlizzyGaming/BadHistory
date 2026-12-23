"""Dump isolated hostile health, death, and movement."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7HD2 no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    u.log("M7HD2 player hp=" + str(char.health) + " dead=" + str(char.dead) + " loaded=" + str(char.loaded_ammo) + " loc=" + str(char.get_actor_location()))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    hostiles.sort(key=lambda h: (h.get_actor_location() - char.get_actor_location()).length())
    for h in hostiles:
        mesh = h.mesh
        mode = None
        anim_mode = None
        try:
            mode = h.character_movement.movement_mode
        except Exception:
            mode = None
        try:
            anim_mode = mesh.get_editor_property("animation_mode") if mesh else None
        except Exception:
            anim_mode = None
        u.log("M7HD2 hostile hp=" + str(h.health) + " dead=" + str(h.dead) + " armed=" + str(h.armed) + " ammo=" + str(h.loaded_ammo) + " speed=" + str(round(h.get_velocity().length(), 1)) + " dist=" + str(round((h.get_actor_location() - char.get_actor_location()).length(), 1)) + " move=" + str(mode) + " anim=" + str(anim_mode) + " loc=" + str(h.get_actor_location()))
    u.log("M7HD2 done")
