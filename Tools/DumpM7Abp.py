"""Dump ABP_Unarmed event graph and probe Control Rig helper signatures."""
import unreal as u
from pathlib import Path

c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
dsl = d.call_method("Read", ("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "", False)).get_editor_property("dsl") or ""
Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\ABP_Unarmed_m7now.txt").write_text(dsl, encoding="utf8")
u.log("M7ABP len=" + str(len(dsl)))

rig = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK")
hctrl = rig.get_hierarchy_controller()
u.log("M7ABP add_control doc=" + str(hctrl.add_control.__doc__)[:500])
ctrl = rig.get_controller()
u.log("M7ABP set_pin_default doc=" + str(getattr(ctrl, "set_pin_default_value", None)))
if hasattr(ctrl, "set_pin_default_value"):
    u.log("M7ABP set_pin_default=" + str(ctrl.set_pin_default_value.__doc__)[:400])
u.log("M7ABP dup=" + str(hasattr(u.EditorAssetLibrary, "duplicate_asset")))
