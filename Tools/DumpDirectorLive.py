"""Dump live combat director graph and traffic count."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Combat/BP_CombatDirector", "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "M7_CombatDirector_live.txt"
out.write_text(dsl, encoding="utf8")
u.log("M7DL len=" + str(len(dsl)))
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    cars = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C"))
    u.log("M7DL cars=" + str(len(cars)))
u.log("M7DL done")
