"""Inspect weapon, audio, physics, and death-related assets for the M7 polish pass."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "M7AssetsInspect.txt"
lines = []

def log(msg):
    lines.append(str(msg))
    u.log("M7A " + str(msg))

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)

def read(path):
    try:
        return d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    except Exception as exc:
        return "READ_FAIL " + str(exc)

for path in [
    "/Game/Combat/BP_Weapon",
    "/Game/Combat/BP_CombatFX",
    "/Game/Pedestrians/BP_Population",
    "/Game/Pedestrians/ABP_NPCLocomotion",
]:
    dsl = read(path)
    name = path.split("/")[-1]
    (out.parent / (name + "_live7b.txt")).write_text(dsl, encoding="utf8")
    log(name + " len=" + str(len(dsl)))

for mesh_path in [
    "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple",
    "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple",
]:
    mesh = a.load_asset(mesh_path)
    log("MESH " + mesh_path + " loaded=" + str(bool(mesh)))
    if mesh:
        try:
            pa = mesh.get_editor_property("physics_asset")
            log("  physics_asset=" + str(pa))
        except Exception as exc:
            log("  physics_asset fail " + str(exc))
        try:
            sockets = mesh.get_editor_property("sockets")
            log("  sockets=" + str(len(sockets) if sockets else 0))
            if sockets:
                for sock in sockets:
                    try:
                        log("   sock " + str(sock.get_editor_property("socket_name")) + " bone=" + str(sock.get_editor_property("bone_name")))
                    except Exception:
                        log("   sock " + str(sock))
        except Exception as exc:
            log("  sockets fail " + str(exc))

registry = u.AssetRegistryHelpers.get_asset_registry()
for cls_name in ["PhysicsAsset", "SoundWave", "SoundCue", "SoundAttenuation", "StaticMesh", "SkeletalMesh"]:
    try:
        assets = registry.get_assets_by_class(u.TopLevelAssetPath("/Script/Engine", cls_name), True)
        log(cls_name + " count=" + str(len(assets)))
        shown = 0
        for asset in assets:
            pkg = str(asset.package_name)
            if pkg.startswith("/Game"):
                log("  " + pkg)
                shown += 1
                if shown >= 40:
                    break
    except Exception as exc:
        log(cls_name + " fail " + str(exc))

for anim_path in [
    "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01",
    "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_02",
    "/Game/Characters/Mannequins/Anims/Pistol/MM_Pistol_Reload",
    "/Game/Characters/Mannequins/Anims/Rifle/MM_Rifle_Reload",
]:
    anim = a.load_asset(anim_path)
    log("ANIM " + anim_path + " loaded=" + str(bool(anim)))
    if anim:
        try:
            log("  length=" + str(anim.get_editor_property("sequence_length")))
        except Exception:
            try:
                log("  play_length=" + str(anim.get_play_length()))
            except Exception as exc:
                log("  length fail " + str(exc))
        try:
            notifies = anim.get_editor_property("notifies")
            log("  notifies=" + str(len(notifies) if notifies else 0))
        except Exception as exc:
            log("  notifies fail " + str(exc))

out.write_text("\n".join(lines), encoding="utf8")
log("wrote " + str(out))
