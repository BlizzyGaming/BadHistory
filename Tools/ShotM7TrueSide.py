"""Capture a true side view of the player weapon hold."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
shot = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_TrueSide.png"
try:
    shot = SHOT
except NameError:
    pass
if not world:
    u.log("M7TS no world")
else:
    pawn = u.GameplayStatics.get_player_pawn(world, 0)
    pc = u.GameplayStatics.get_player_controller(world, 0)
    yaw = pawn.get_actor_rotation().yaw + 90.0
    pc.set_control_rotation(u.Rotator(0.0, -8.0, yaw))
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, shot)
    u.log("M7TS slot=" + str(pawn.get_editor_property("weapon_slot")) + " yaw=" + str(yaw) + " shot=" + shot)
