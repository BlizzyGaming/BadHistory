"""Release E and sample conversation state."""
import unreal as u

def log(msg):
    u.log("TALKPIE2 " + str(msg)[:800])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
u.KismetSystemLibrary.execute_console_command(world, "Input.-key E true", None)
pop_cls = u.load_class(None, "/Game/Pedestrians/BP_Population.BP_Population_C")
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
pops = list(u.GameplayStatics.get_all_actors_of_class(world, pop_cls))
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
talk = [ped for ped in peds if ped.get_editor_property("talking")]
log("caption=" + str(pops[0].get_editor_property("caption") if pops else None))
log("speaker=" + str(pops[0].get_editor_property("speaker") if pops else None))
log("talking=" + str(len(talk)))
if talk:
    log("talk ped speed=" + str(talk[0].get_velocity()))
log("done")
