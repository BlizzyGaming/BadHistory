"""Return the player to the Las Vegas start."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7ST no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    if not char:
        pawn = u.GameplayStatics.get_player_pawn(world, 0)
        u.log("M7ST pawn=" + str(pawn.get_class().get_name() if pawn else None))
    else:
        char.set_actor_location(u.Vector(-1600.0, -3000.0, 104.15), False, True)
        u.log("M7ST hp=" + str(char.health) + " slot=" + str(char.weapon_slot) + " loaded=" + str(char.loaded_ammo) + " holstered=" + str(char.holstered) + " loc=" + str(char.get_actor_location()))
    u.log("M7ST done")
