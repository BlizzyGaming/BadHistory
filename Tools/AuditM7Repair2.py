"""Deeper audit of input mappings, blend spaces, weapon sockets, and skeletons."""
import unreal as u

def log(msg):
    u.log("M7AU2 " + str(msg))

# Input mapping context internals
for path in [
    "/Game/Input/IMC_Default",
    "/Game/Input/IMC_MouseLook",
    "/Game/Combat/Input/IMC_Combat",
]:
    imc = u.EditorAssetLibrary.load_asset(path)
    log("imc " + path)
    if not imc:
        continue
    for prop in ["mappings", "default_key_mappings", "mapping_profile_overrides"]:
        try:
            val = imc.get_editor_property(prop)
            log("  " + prop + " type=" + type(val).__name__ + " val=" + str(val)[:400])
        except Exception as exc:
            log("  " + prop + " fail " + repr(exc)[:120])
    try:
        log("  props=" + ",".join([p for p in dir(imc) if not p.startswith("_")][:80]))
    except Exception:
        pass

# Blend space speeds
bs = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run")
log("bs=" + str(bs))
if bs:
    for prop in ["axis_to_scale_animation", "blend_parameters", "sample_data"]:
        try:
            val = bs.get_editor_property(prop)
            log("  bs " + prop + "=" + str(val)[:800])
        except Exception as exc:
            log("  bs " + prop + " fail " + repr(exc)[:120])
    try:
        samples = bs.get_editor_property("sample_data")
        for s in samples:
            anim = s.get_editor_property("animation")
            sample = s.get_editor_property("sample_value")
            log("  sample " + str(anim.get_name() if anim else None) + " " + str(sample))
    except Exception as exc:
        log("  samples fail " + repr(exc)[:160])

# Character mesh / skeleton
bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = u.get_default_object(bp.generated_class())
mesh = cdo.get_editor_property("mesh")
sk = mesh.get_editor_property("skeletal_mesh_asset") if mesh else None
log("player mesh=" + str(sk))
if sk:
    try:
        log("player skeleton=" + str(sk.get_editor_property("skeleton")))
    except Exception as exc:
        log("player skeleton fail " + repr(exc)[:80])
    for sock in ["HandGrip_R", "HandGrip_L", "hand_r", "hand_l"]:
        try:
            s = mesh.find_socket(sock) if hasattr(mesh, "find_socket") else None
            log("mesh socket " + sock + "=" + str(s))
        except Exception as exc:
            log("mesh socket " + sock + " fail " + repr(exc)[:80])

# Weapon sockets and bounds
for path in [
    "/Game/Combat/Weapons/Meshes/SM_M1911",
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Shotgun",
    "/Game/Combat/Weapons/Meshes/SM_Rifle",
]:
    mesh_asset = u.EditorAssetLibrary.load_asset(path)
    log("weapon " + path + "=" + str(mesh_asset))
    if not mesh_asset:
        continue
    try:
        bounds = mesh_asset.get_bounds()
        log("  bounds origin=" + str(bounds.origin) + " extent=" + str(bounds.box_extent))
    except Exception as exc:
        log("  bounds fail " + repr(exc)[:80])
    for sock in ["Grip", "LeftGrip", "Muzzle"]:
        try:
            s = mesh_asset.find_socket(sock)
            if s:
                log("  sock " + sock + " loc=" + str(s.get_editor_property("relative_location")) + " rot=" + str(s.get_editor_property("relative_rotation")))
            else:
                log("  sock " + sock + "=None")
        except Exception as exc:
            log("  sock " + sock + " fail " + repr(exc)[:100])

# Anim skeleton compatibility
for path in [
    "/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS",
    "/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS",
    "/Game/Characters/Mannequins/Anims/Pistol/Walk/MF_Pistol_Walk_Fwd",
    "/Game/Characters/Mannequins/Anims/Rifle/Walk/MF_Rifle_Walk_Fwd",
    "/Game/Combat/Anims/MM_CombatIdle",
]:
    anim = u.EditorAssetLibrary.load_asset(path)
    log("anim " + path + "=" + str(anim))
    if anim:
        try:
            log("  skeleton=" + str(anim.get_editor_property("skeleton")))
        except Exception as exc:
            log("  skeleton fail " + repr(exc)[:80])
        try:
            log("  additive=" + str(anim.get_editor_property("additive_anim_type")))
        except Exception:
            pass

# Control rig
cr = u.EditorAssetLibrary.load_asset("/Game/Combat/Rigs/CR_WeaponHold")
log("cr=" + str(cr))

# Player controller mappings
pc = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController")
log("pc=" + str(pc))

log("done")
