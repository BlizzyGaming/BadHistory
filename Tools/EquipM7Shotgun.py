import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pawn.call_method("SelectWeapon", (3,))
u.log("M7EQ shotgun slot=" + str(pawn.get_editor_property("weapon_slot")))
