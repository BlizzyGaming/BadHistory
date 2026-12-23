"""Confirm live pitch invert and Silverline look-delay graphs."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))

def log(msg):
    u.log("LOOKVER " + str(msg)[:1000])

pawn = d.call_method("Read", ("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase", "", False)).get_editor_property("dsl")
silver = d.call_method("Read", ("/Game/Vehicles/BP_Silverline", "", False)).get_editor_property("dsl")
(out / "BP_VehicleAdvPawnBase_lookver.txt").write_text(pawn or "", encoding="utf8")
(out / "BP_Silverline_lookver.txt").write_text(silver or "", encoding="utf8")
log("pawn invert=" + str("ActionValue -1.0" in (pawn or "") or "(* ActionValue -1.0)" in (pawn or "")))
log("pawn clamp=" + str("LookPitchMin" in (pawn or "")))
log("silver gamepad=" + str("Gamepad_RightY" in (silver or "")))
log("silver mouse=" + str("GetInputMouseDelta" in (silver or "")))
log("in_play=" + str(u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()))
log("done")
