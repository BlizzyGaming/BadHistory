import unreal as u
from pathlib import Path
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
for path in [
    "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter",
    "/Game/Combat/BP_HostileNPC",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Combat/BP_CombatDirector",
    "/Game/Pedestrians/BP_WalkRoute",
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_live7now.txt")).write_text(dsl, encoding="utf8")
    u.log("DUMP " + path + " " + str(len(dsl)))
