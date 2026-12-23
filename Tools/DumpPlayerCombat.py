"""Dump extra player combat fields."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7PC no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    names = ["health", "weapon_slot", "weapon_name", "holstered", "loaded_ammo", "reserve_ammo", "mag_size", "reloading", "reload_until", "reload_time", "equipping", "aiming", "blocking", "dead", "loaded1", "reserve1", "loaded2", "reserve2"]
    for name in names:
        try:
            u.log("M7PC " + name + "=" + str(getattr(char, name)))
        except Exception as exc:
            u.log("M7PC " + name + " err " + repr(exc))
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    u.log("M7PC fx=" + str(len(fx)))
    u.log("M7PC done")
