"""Read spring-arm pitch after clamp pulses."""
import unreal as u

def log(msg):
    u.log("READC " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
rot = arm.get_editor_property("relative_rotation")
log("arm=" + str(rot) + " pitch=" + str(round(rot.pitch, 3)))
