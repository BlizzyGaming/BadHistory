"""Screenshot the current vehicle camera and optionally inject more look."""
import unreal as u

def log(msg):
    u.log("CAMSHOT " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pc = u.GameplayStatics.get_player_controller(world, 0)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
arm = pawn.get_editor_property("back_spring_arm")
cam = pc.player_camera_manager
log("arm=" + str(arm.get_editor_property("relative_rotation")))
log("cam=" + str(cam.get_camera_rotation()) + " loc=" + str(cam.get_camera_location()))
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixPitch.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
log("SHOT " + path)
log("done")
