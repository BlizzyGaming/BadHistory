"""Sample pedestrian flee speeds after returning to the Strip."""
import unreal as u

def log(msg):
    u.log("PIES9 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)))
fast = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    react = int(ped.get_editor_property("reaction_code"))
    anim = ped.get_editor_property("mesh").get_anim_instance()
    gs = float(anim.get_editor_property("ground_speed")) if anim else -1.0
    sm = anim.get_editor_property("should_move") if anim else None
    max_speed = ped.get_editor_property("character_movement").get_editor_property("max_walk_speed")
    talking = ped.get_editor_property("talking")
    if speed > 220.0 or react > 0 or talking:
        fast += 1
        log("STATE react=" + str(react) + " talk=" + str(talking) + " speed=" + str(round(speed, 1)) + " gs=" + str(round(gs, 1)) + " should=" + str(sm) + " max=" + str(round(max_speed, 1)))
log("flagged=" + str(fast))
# idle vs walk snapshot
idle = walk = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    if speed > 8.0:
        walk += 1
    else:
        idle += 1
log("idle=" + str(idle) + " walk=" + str(walk))
log("done")
