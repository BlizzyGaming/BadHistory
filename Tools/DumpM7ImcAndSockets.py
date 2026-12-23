"""Dump full input mappings and skeleton grip sockets."""
import unreal as u

def log(msg):
    u.log("M7IMC " + str(msg))

for path in ["/Game/Input/IMC_Default", "/Game/Combat/Input/IMC_Combat"]:
    imc = u.EditorAssetLibrary.load_asset(path)
    data = imc.get_editor_property("default_key_mappings")
    mappings = data.get_editor_property("mappings")
    log(path + " count=" + str(len(mappings)))
    for m in mappings:
        action = m.get_editor_property("action")
        key = m.get_editor_property("key")
        log("  " + str(action.get_name() if action else None) + " -> " + str(key))

skel = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin")
log("skel=" + str(skel))
for sock_name in ["HandGrip_R", "HandGrip_L"]:
    try:
        sock = skel.find_socket(sock_name) if hasattr(skel, "find_socket") else None
        log("skel find " + sock_name + "=" + str(sock))
    except Exception as exc:
        log("skel find " + sock_name + " fail " + repr(exc)[:100])
try:
    sockets = skel.get_editor_property("sockets")
    log("skel sockets count=" + str(len(sockets) if sockets else 0))
    for s in sockets or []:
        name = str(s.get_editor_property("socket_name"))
        if "Hand" in name or "hand" in name or "Grip" in name:
            log("  " + name + " bone=" + str(s.get_editor_property("bone_name")) + " loc=" + str(s.get_editor_property("relative_location")) + " rot=" + str(s.get_editor_property("relative_rotation")))
except Exception as exc:
    log("skel sockets fail " + repr(exc)[:160])

mesh = u.EditorAssetLibrary.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple")
try:
    sockets = mesh.get_editor_property("sockets")
    log("quinn sockets=" + str(len(sockets) if sockets else 0))
except Exception as exc:
    log("quinn sockets fail " + repr(exc)[:120])
for sock_name in ["HandGrip_R", "HandGrip_L"]:
    try:
        sock = mesh.find_socket(sock_name)
        if sock:
            log("quinn " + sock_name + " bone=" + str(sock.get_editor_property("bone_name")) + " loc=" + str(sock.get_editor_property("relative_location")) + " rot=" + str(sock.get_editor_property("relative_rotation")))
        else:
            log("quinn " + sock_name + "=None")
    except Exception as exc:
        log("quinn " + sock_name + " fail " + repr(exc)[:100])
log("done")
