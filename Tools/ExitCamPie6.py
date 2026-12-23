"""Confirm on-foot possession after exit."""
import unreal as u

def log(msg):
    u.log("EXIT6 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.SystemLibrary.execute_console_command(world, "Input.-key F true", None)
u.SystemLibrary.execute_console_command(world, "Input.-key LeftShift true", None)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))
if pawn and "ThirdPerson" in pawn.get_class().get_name():
    pc.set_control_rotation(u.Rotator(0.0, 10.0, 30.0))
    log("footlook=" + str(pc.get_control_rotation()))
    mesh = pawn.get_editor_property("mesh")
    log("mesh visible=" + str(mesh.is_visible()) + " anim=" + str(mesh.get_editor_property("anim_class")))
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixExit.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
log("SHOT " + path)
log("done")
