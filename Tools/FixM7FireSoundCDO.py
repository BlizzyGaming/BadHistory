"""Store FireSound CDO values as asset path strings."""
import unreal as u

a = u.EditorAssetLibrary
pairs = {
    "/Game/Combat/BP_Weapon_M1911": "/Game/Combat/Audio/SW_M1911_Fire_Near.SW_M1911_Fire_Near",
    "/Game/Combat/BP_Weapon_Revolver": "/Game/Combat/Audio/SW_Revolver_Fire_Near.SW_Revolver_Fire_Near",
    "/Game/Combat/BP_Weapon_Shotgun": "/Game/Combat/Audio/SW_Shotgun_Fire_Near.SW_Shotgun_Fire_Near",
    "/Game/Combat/BP_Weapon_Rifle": "/Game/Combat/Audio/SW_Rifle_Fire_Near.SW_Rifle_Fire_Near",
}
for path, sound in pairs.items():
    cls = u.load_class(None, path + "." + path.split("/")[-1] + "_C")
    cdo = u.get_default_object(cls)
    try:
        cdo.set_editor_property("fire_sound", sound)
        u.log("M7FSND " + path + " fire_sound=" + str(cdo.get_editor_property("fire_sound")))
    except Exception as exc:
        u.log("M7FSND " + path + " fail " + repr(exc))
    bp = a.load_asset(path)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    a.save_loaded_asset(bp, False)
u.log("M7FSND done")
