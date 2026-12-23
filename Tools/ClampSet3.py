"""Read the downward pitch clamp and screenshot."""
import unreal as u

def log(msg):
    u.log("CLAMPSET3 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
rot = arm.get_editor_property("relative_rotation")
log("after down clamp arm=" + str(rot))
log("cam=" + str(cam.get_camera_rotation()) + " z=" + str(round(cam.get_camera_location().z, 1)))
log("roll=" + str(round(rot.roll, 3)))
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixClamp.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
log("SHOT " + path)
