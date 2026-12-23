import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
slot = 1
try:
    slot = SLOT
except NameError:
    pass
pawn.call_method("SelectWeapon", (slot,))
u.log("M7EQ slot=" + str(pawn.get_editor_property("weapon_slot")))
