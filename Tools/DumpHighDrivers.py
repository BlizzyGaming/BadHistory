"""Find traffic driver meshes sitting too high."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7HD no game world")
else:
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    u.log("M7HD cars=" + str(len(cars)))
    for car in cars:
        for comp in car.get_components_by_class(u.SkeletalMeshComponent):
            if comp.get_name() == "Mesh":
                continue
            rel = comp.get_editor_property("relative_location")
            u.log("M7HD " + car.get_name() + " " + comp.get_name() + " z=" + str(rel.z) + " speed=" + str(round(car.get_velocity().length(), 1)))
    u.log("M7HD done")
