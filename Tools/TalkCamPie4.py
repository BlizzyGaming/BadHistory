"""Sample conversation after E, then release the key."""
import unreal as u

def log(msg):
    u.log("TALKPIE4 " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pop_cls = u.load_class(None, "/Game/Pedestrians/BP_Population.BP_Population_C")
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
pops = list(u.GameplayStatics.get_all_actors_of_class(world, pop_cls))
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
talk = [ped for ped in peds if ped.get_editor_property("talking")]
log("caption=" + str(pops[0].get_editor_property("caption") if pops else None))
log("speaker=" + str(pops[0].get_editor_property("speaker") if pops else None))
log("talking=" + str(len(talk)))
u.SystemLibrary.execute_console_command(world, "Input.-key E true", None)
path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixTalk.png"
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
log("SHOT " + path)
log("done")
