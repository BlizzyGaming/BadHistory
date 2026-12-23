"""Dump traffic combat property names and values."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7TPX no game world")
else:
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    if cars:
        names = [n for n in dir(cars[0]) if "combat" in n.lower() or "react" in n.lower() or "hold" in n.lower()]
        u.log("M7TPX props=" + ",".join(names))
        now = u.GameplayStatics.get_time_seconds(world)
        reacting = 0
        for car in cars:
            until = getattr(car, "combat_react_until", None)
            hold = getattr(car, "combat_hold", None)
            mode = getattr(car, "combat_react_mode", None)
            if until and until > now:
                reacting += 1
            u.log("M7TPX car until=" + str(until) + " hold=" + str(hold) + " mode=" + str(mode) + " speed=" + str(round(car.get_velocity().length(), 1)))
        u.log("M7TPX reacting=" + str(reacting) + " now=" + str(now))
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    u.log("M7TPX fx=" + str(len(fx)))
    u.log("M7TPX done")
