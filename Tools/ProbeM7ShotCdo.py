import unreal as u
bp = u.EditorAssetLibrary.load_asset("/Game/Combat/BP_CombatShot")
cdo = u.get_default_object(bp.generated_class())
for name in ("shot_range", "shot_damage", "life_left", "impact_point", "trace_end"):
    try:
        u.log("M7CDO " + name + "=" + str(cdo.get_editor_property(name)))
    except Exception as exc:
        u.log("M7CDO " + name + " fail " + repr(exc))
