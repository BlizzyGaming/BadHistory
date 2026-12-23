"""Release F and report the possessed pawn."""
import unreal as u

def log(msg):
    u.log("RELEASEF " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.SystemLibrary.execute_console_command(world, "Input.-key F true", None)
player = u.GameplayStatics.get_player_pawn(world, 0)
log("pawn after=" + str(player.get_class().get_name() if player else None))
if player and "Silverline" in player.get_class().get_name():
    arm = player.get_editor_property("back_spring_arm")
    log("arm=" + str(arm.get_editor_property("relative_rotation")))
    log("speed=" + str(player.get_velocity()))
log("done")
