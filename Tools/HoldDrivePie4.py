"""Sample brake speed, release S, and check nearby pedestrian reactions."""
import unreal as u

def log(msg):
    u.log("HOLD4 " + str(msg)[:900])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
speed = (pawn.get_velocity().x ** 2 + pawn.get_velocity().y ** 2) ** 0.5
log("brake speed=" + str(round(speed, 1)) + " loc=" + str(pawn.get_actor_location()))
u.SystemLibrary.execute_console_command(world, "Input.-key S true", None)
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
react = run = 0
for ped in peds:
    code = int(ped.get_editor_property("reaction_code"))
    pspeed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    if code > 0:
        react += 1
        log("REACT code=" + str(code) + " speed=" + str(round(pspeed, 1)))
    if pspeed > 220.0:
        run += 1
log("react=" + str(react) + " run=" + str(run) + " peds=" + str(len(peds)))
log("done")
