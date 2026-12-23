"""Check debug light visibility, talk, reactions, then restore debug off."""
import unreal as u

def log(msg):
    u.log("REG2 " + str(msg)[:1100])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
light_cls = u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C")
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
lights = list(u.GameplayStatics.get_all_actors_of_class(world, light_cls))
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)

for i, light in enumerate(lights):
    lamp = light.get_editor_property("lamp_mesh")
    log("LIGHT " + str(i) + " debug=" + str(light.get_editor_property("debug_visuals")) + " vis=" + str(lamp.is_visible() if lamp else None) + " phase=" + str(light.get_editor_property("phase")))

# Restore default hidden debug visuals
for light in lights:
    light.set_editor_property("debug_visuals", False)

talk = 0
react = 0
run = 0
arrived = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    if ped.get_editor_property("talking"):
        talk += 1
    if int(ped.get_editor_property("reaction_code")) > 0:
        react += 1
        log("REACT code=" + str(ped.get_editor_property("reaction_code")) + " speed=" + str(round(speed, 1)))
    if speed > 220.0:
        run += 1
    if ped.get_editor_property("arrived"):
        arrived += 1
log("talk=" + str(talk) + " react=" + str(react) + " run=" + str(run) + " arrived=" + str(arrived) + " peds=" + str(len(peds)))

# Place a Silverline near the closest pedestrian to provoke a vehicle reaction.
if peds and silvers and player:
    ped = min(peds, key=lambda actor: (actor.get_actor_location() - player.get_actor_location()).length())
    car = silvers[0]
    dest = ped.get_actor_location() + u.Vector(220.0, 0.0, 20.0)
    car.set_actor_location(dest, False, True)
    log("placed silver near ped dist=" + str(round((car.get_actor_location() - ped.get_actor_location()).length(), 1)))

log("pawn=" + str(player.get_class().get_name() if player else None))
log("done")
