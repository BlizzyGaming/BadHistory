"""Dump traffic combat reaction fields."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TR no game world")
else:
    now = u.GameplayStatics.get_time_seconds(world)
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    reacting = 0
    moving = 0
    for car in cars:
        speed = car.get_velocity().length()
        if speed > 40:
            moving += 1
        try:
            until = car.combat_react_until
            mode = car.combat_react_mode
        except Exception:
            until = -1
            mode = -1
        if until > now:
            reacting += 1
            u.log("M7TR react mode=" + str(mode) + " speed=" + str(round(speed, 1)) + " until=" + str(until))
    u.log("M7TR cars=" + str(len(cars)) + " moving=" + str(moving) + " reacting=" + str(reacting) + " now=" + str(now))
    u.log("M7TR done")
