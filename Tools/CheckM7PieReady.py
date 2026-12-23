"""Confirm PIE world is ready."""
import unreal as u

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0) if world else None
u.log("M7READY in_play=" + str(level.is_in_play_in_editor()) + " world=" + str(bool(world)) + " pawn=" + str(pawn.get_name() if pawn else None))
