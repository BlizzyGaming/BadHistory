"""Release F, confirm on-foot possession, and test mouse look."""
import unreal as u

def log(msg):
    u.log("EXIT3 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.SystemLibrary.execute_console_command(world, "Input.-key F true", None)
pawn = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("pawn=" + str(pawn.get_class().get_name() if pawn else None))
if pawn and pawn.get_class().get_name().startswith("BP_ThirdPersonCharacter"):
    before = pc.get_control_rotation()
    pc.set_control_rotation(u.Rotator(0.0, -12.0, 55.0))
    after = pc.get_control_rotation()
    log("footlook before=" + str(before) + " after=" + str(after))
    log("hidden=" + str(pawn.hidden) if hasattr(pawn, "hidden") else "hidden=?")
    try:
        log("actor hidden=" + str(pawn.get_editor_property("hidden")))
    except Exception:
        pass
    log("visible mesh=" + str(pawn.get_editor_property("mesh").is_visible()))
light_cls = u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C")
lights = list(u.GameplayStatics.get_all_actors_of_class(world, light_cls))
hidden = 0
for light in lights:
    lamp = light.get_editor_property("lamp_mesh")
    if lamp and not lamp.is_visible():
        hidden += 1
log("lights hidden=" + str(hidden) + "/" + str(len(lights)))
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixExit.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
log("SHOT " + path)
log("done")
