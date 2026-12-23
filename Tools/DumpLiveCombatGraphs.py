"""Dump live combat-related Blueprint graphs and HUD markers."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)

def read(path):
    return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""

paths = [
    "/Game/Pedestrians/BP_StreetHUD",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Pedestrians/BP_CityMode",
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Traffic/BP_TrafficCar",
]
for path in paths:
    dsl = read(path)
    name = path.split("/")[-1]
    (out / (name + "_live7.txt")).write_text(dsl, encoding="utf8")
    u.log("M7L " + name + " len=" + str(len(dsl)) + " health=" + str("HEALTH" in dsl) + " maxhp=" + str("MaxHealth" in dsl) + " director=" + str("BP_CombatDirector" in dsl) + " combat=" + str("CombatReactUntil" in dsl or "ReportDanger" in dsl or "ApplyCombatDamage" in dsl))
