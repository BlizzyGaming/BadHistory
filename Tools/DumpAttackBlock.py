"""Save the live character attack event for patching."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "", False)).get_editor_property("dsl") or ""
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
(out / "M7_Character_livecombat.txt").write_text(dsl, encoding="utf8")
u.log("M7ATK len=" + str(len(dsl)) + " sphere=" + str("SphereTraceSingle" in dsl) + " los=" + str("LineOfSightTo" in dsl))
