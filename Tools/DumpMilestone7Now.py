import unreal as u
from pathlib import Path
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
for path, name in [
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "M7_Character_now.txt"),
    ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController", "M7_Controller_now.txt"),
    ("/Game/Pedestrians/BP_StreetHUD", "M7_StreetHUD_now.txt"),
    ("/Game/Pedestrians/BP_CityMode", "M7_CityMode_now.txt"),
    ("/Game/Pedestrians/BP_Pedestrian", "M7_Pedestrian_now.txt"),
    ("/Game/Combat/BP_HostileNPC", "M7_Hostile_now.txt"),
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / name).write_text(dsl, encoding="utf8")
    u.log("DUMP " + name + " len=" + str(len(dsl)) + " dmg=" + str("ApplyCombatDamage" in dsl) + " combat=" + str("IMC_Combat" in dsl or "HEALTH" in dsl or "BP_CombatDirector" in dsl or "ReportDanger" in dsl))
