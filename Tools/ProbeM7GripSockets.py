"""Compute socket-based grip offsets and list hold animations."""
import traceback
import unreal as u

def log(msg):
    u.log("M7SK " + str(msg))

try:
    meshes = [
        ("SM_M1911", "/Game/Combat/Weapons/Meshes/SM_M1911.SM_M1911", 2.0, 90.0, -8.0),
        ("SM_Revolver", "/Game/Combat/Weapons/Meshes/SM_Revolver.SM_Revolver", 2.0, 90.0, -6.0),
        ("SM_Shotgun", "/Game/Combat/Weapons/Meshes/SM_Shotgun.SM_Shotgun", 0.0, 90.0, 0.0),
        ("SM_Rifle", "/Game/Combat/Weapons/Meshes/SM_Rifle.SM_Rifle", 0.0, 90.0, 0.0),
    ]
    for name, path, pitch, yaw, roll in meshes:
        mesh = u.EditorAssetLibrary.load_asset(path)
        log(name + " loaded=" + str(bool(mesh)) + " class=" + str(mesh.get_class().get_name() if mesh else None))
        if not mesh:
            continue
        sockets = []
        try:
            sockets = list(mesh.get_editor_property("sockets") or [])
        except Exception as exc:
            log(name + " sockets prop fail " + repr(exc))
        log(name + " socket count=" + str(len(sockets)))
        rot = u.Rotator(roll, pitch, yaw)
        log(name + " rotator=" + str(rot) + " has_rotate=" + str(hasattr(rot, "rotate_vector")))
        for sock in sockets:
            sock_name = str(sock.get_editor_property("socket_name"))
            loc = sock.get_editor_property("relative_location")
            srot = sock.get_editor_property("relative_rotation")
            try:
                rotated = u.MathLibrary.quat_rotate_vector(rot.quaternion(), loc)
            except Exception as exc:
                log(name + " rotate fail " + repr(exc))
                rotated = loc
            rel = u.Vector(-rotated.x, -rotated.y, -rotated.z)
            log(name + " " + sock_name + " loc=" + str(loc) + " rot=" + str(srot) + " rotated=" + str(rotated) + " relToHand=" + str(rel))

    for root in (
        "/Game/Characters/Mannequins/Anims/Pistol",
        "/Game/Characters/Mannequins/Anims/Rifle",
    ):
        assets = u.EditorAssetLibrary.list_assets(root, True, False)
        for a in assets:
            low = a.lower()
            if any(k in low for k in ("idle", "ads", "walk", "jog", "equip", "fire", "reload")):
                log("anim " + a)

    assets = u.EditorAssetLibrary.list_assets("/Game", True, False)
    for a in assets:
        if "NS_" in a or "Niagara" in a:
            log("niagara " + a)
    log("done")
except Exception:
    log("crash " + traceback.format_exc())
