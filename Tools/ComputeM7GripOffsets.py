"""Compute HandGrip_R relative offsets that place each weapon Grip socket in the palm."""
import traceback
import unreal as u

def log(msg):
    u.log("M7GO " + str(msg))

try:
    specs = [
        ("SM_M1911", "/Game/Combat/Weapons/Meshes/SM_M1911.SM_M1911", 2.0, 90.0, -8.0),
        ("SM_Revolver", "/Game/Combat/Weapons/Meshes/SM_Revolver.SM_Revolver", 2.0, 90.0, -6.0),
        ("SM_Shotgun", "/Game/Combat/Weapons/Meshes/SM_Shotgun.SM_Shotgun", 0.0, 90.0, 0.0),
        ("SM_Rifle", "/Game/Combat/Weapons/Meshes/SM_Rifle.SM_Rifle", 0.0, 90.0, 0.0),
    ]
    for name, path, pitch, yaw, roll in specs:
        mesh = u.EditorAssetLibrary.load_asset(path)
        rot = u.Rotator(roll, pitch, yaw)
        log(name + " find_socket=" + str(hasattr(mesh, "find_socket")))
        for sock_name in ("Grip", "LeftGrip", "Muzzle"):
            sock = None
            try:
                sock = mesh.find_socket(sock_name)
            except Exception as exc:
                log(name + " find_socket fail " + repr(exc))
            if not sock:
                log(name + " missing " + sock_name)
                continue
            loc = sock.get_editor_property("relative_location")
            rotated = u.MathLibrary.quat_rotate_vector(rot.quaternion(), loc)
            rel = u.Vector(-rotated.x, -rotated.y, -rotated.z)
            log(name + " " + sock_name + " loc=" + str(loc) + " rotated=" + str(rotated) + " rel=" + str(rel))
    log("done")
except Exception:
    log("crash " + traceback.format_exc())
