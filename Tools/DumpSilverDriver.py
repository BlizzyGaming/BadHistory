"""Dump Silverline driver reference and exit-related state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.log("M7SD pawn=" + str(pawn.get_class().get_name() if pawn else None))
if pawn and pawn.get_class().get_name().startswith("BP_Silverline"):
    driver = None
    try:
        driver = pawn.get_editor_property("driver")
    except Exception as exc:
        u.log("M7SD driver err " + repr(exc))
    u.log("M7SD driver=" + str(driver) + " speed=" + str(round(pawn.get_velocity().length(), 1)) + " held=" + str(getattr(pawn, "interaction_held", None)))
    try:
        u.log("M7SD exitspeed=" + str(pawn.get_editor_property("exit_speed")))
    except Exception as exc:
        u.log("M7SD exitspeed err " + repr(exc))
    if driver:
        u.log("M7SD driver slot=" + str(driver.weapon_slot) + " loaded=" + str(driver.loaded_ammo) + " hidden=" + str(driver.hidden))
u.log("M7SD done")
