import unreal as u
a = u.EditorAssetLibrary
for p in [
    "/Engine/EngineSounds/Special_Attack_PSM",
    "/Engine/EngineSounds/Normal_Attack",
    "/Engine/EngineSounds/1kSineTonePing",
    "/Engine/EngineSounds/Duck_Normal_Attack_MixMod",
    "/Game/Vehicles/Audio/Skid",
    "/Game/Vehicles/Audio/Horn",
    "/Engine/VREditor/Sounds/UI/Click_on_Button",
]:
    obj = a.load_asset(p)
    u.log("SND " + p + " " + (obj.get_class().get_name() if obj else "MISSING"))
