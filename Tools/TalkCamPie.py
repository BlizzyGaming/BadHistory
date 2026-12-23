"""Press E through the console while the talk prompt is visible."""
import unreal as u

def log(msg):
    u.log("TALKPIE " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pop_cls = u.load_class(None, "/Game/Pedestrians/BP_Population.BP_Population_C")
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
pops = list(u.GameplayStatics.get_all_actors_of_class(world, pop_cls))
log("caption before=" + str(pops[0].get_editor_property("caption") if pops else None))
u.KismetSystemLibrary.execute_console_command(world, "Input.+key E true", None)
log("pressed E")
