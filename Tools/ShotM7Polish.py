"""Capture a Milestone 7 polish screenshot during PIE."""
import unreal as u

path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7_Polish.png"
try:
    path = SHOT
except NameError:
    path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7_Polish.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
u.log("M7SHOT " + path)
