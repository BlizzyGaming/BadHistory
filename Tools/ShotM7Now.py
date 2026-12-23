"""Capture the current PIE view without changing camera or weapon pose."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
shot = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7G_Now.png"
try:
    shot = SHOT
except NameError:
    pass
if not world:
    u.log("M7NOW no world")
else:
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, shot)
    u.log("M7NOW shot " + shot)
