"""Dump live pedestrian combat-related graph and properties."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Pedestrians/BP_Pedestrian", "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "M7_Pedestrian_livecombat.txt"
out.write_text(dsl, encoding="utf8")
u.log("M7PL combat=" + str("DangerUntil" in dsl) + " healthbegin=" + str("MaxHealth" in dsl.split("ReceiveBeginPlay")[1][:800] if "ReceiveBeginPlay" in dsl else False) + " len=" + str(len(dsl)))
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    if peds:
        p = peds[0]
        u.log("M7PL sample hp=" + str(getattr(p, "health", None)) + " max=" + str(getattr(p, "max_health", None)) + " code=" + str(getattr(p, "reaction_code", None)) + " dead=" + str(getattr(p, "dead", None)))
u.log("M7PL done")
