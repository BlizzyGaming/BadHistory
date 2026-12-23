"""Capture a driving HUD screenshot during PIE."""
import unreal as u

path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7_DriveHUD.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
u.log("M7DSHOT " + path)
