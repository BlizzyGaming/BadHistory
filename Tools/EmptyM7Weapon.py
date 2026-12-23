"""Force the drawn weapon empty, then fire to test the empty click path."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7EMP no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    char.set_editor_property("loaded_ammo", 0)
    u.log("M7EMP loaded=" + str(char.loaded_ammo) + " slot=" + str(char.weapon_slot) + " holstered=" + str(char.holstered))
