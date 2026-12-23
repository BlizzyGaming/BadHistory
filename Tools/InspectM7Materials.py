import unreal as u
from pathlib import Path
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
lines = []
for path in [
    "/Game/Combat/Weapons/Materials/M_M1911",
    "/Game/Combat/Weapons/Materials/M_Revolver",
    "/Game/Combat/Weapons/Materials/M_Rifle",
    "/Game/Combat/Weapons/Materials/M_ShotgunMetal",
    "/Game/Combat/Weapons/Materials/M_ShotgunWood",
    "/Game/Combat/Weapons/Textures/T_M1911_Albedo",
    "/Game/Combat/Audio/SW_M1911_Fire_Near",
    "/Game/Combat/Audio/SW_Revolver_Fire_Near",
    "/Game/Combat/Audio/SW_Shotgun_Fire_Near",
    "/Game/Combat/Audio/SW_Rifle_Fire_Near",
]:
    asset = u.EditorAssetLibrary.load_asset(path)
    lines.append(path + " class=" + (asset.get_class().get_name() if asset else "MISSING"))
    if asset and "SW_" in path:
        for prop in ["duration", "num_channels", "sample_rate", "sound_group"]:
            try:
                lines.append("  " + prop + "=" + str(asset.get_editor_property(prop)))
            except Exception as exc:
                lines.append("  " + prop + " fail " + repr(exc))
    if asset and path.endswith("Albedo"):
        try:
            lines.append("  size=" + str(asset.blueprint_get_size_x()) + "x" + str(asset.blueprint_get_size_y()))
        except Exception as exc:
            lines.append("  size fail " + repr(exc))
(out / "M7MatInspect.txt").write_text("\n".join(lines), encoding="utf8")
u.log("M7M inspect written")
