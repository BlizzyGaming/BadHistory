import unreal as u
bp = u.EditorAssetLibrary.load_asset("/Game/Combat/BP_CombatShot")
cdo = u.get_default_object(bp.generated_class())
cdo.set_editor_property("shot_range", 4500.0)
cdo.set_editor_property("shot_damage", 18.0)
cdo.set_editor_property("life_left", 0.12)
u.EditorAssetLibrary.save_loaded_asset(bp, False)
u.log("M7CDO range=" + str(cdo.get_editor_property("shot_range")) + " life=" + str(cdo.get_editor_property("life_left")))
