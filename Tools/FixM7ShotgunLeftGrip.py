"""Move the shotgun LeftGrip socket to a reachable forend point."""
import unreal as u

def log(msg):
    u.log("M7SG " + str(msg))

mesh = u.EditorAssetLibrary.load_asset("/Game/Combat/Weapons/Meshes/SM_Shotgun")
if not mesh:
    raise RuntimeError("SM_Shotgun missing")

existing = mesh.find_socket("LeftGrip")
if existing:
    mesh.remove_socket(existing)
sock = u.StaticMeshSocket(outer=mesh)
sock.set_editor_property("socket_name", "LeftGrip")
sock.set_editor_property("relative_location", u.Vector(1.0, 0.0, 1.4))
sock.set_editor_property("relative_rotation", u.Rotator(0.0, 0.0, 0.0))
mesh.add_socket(sock)
found = mesh.find_socket("LeftGrip")
log("LeftGrip loc=" + str(found.relative_location if found else None))
u.EditorAssetLibrary.save_loaded_asset(mesh, False)

bp = u.EditorAssetLibrary.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
path = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.BP_ThirdPersonCharacter"
dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
old = """        (set `self.LeftHandIK` 1.0)
        (set `self.LeftGripX` 14.0)
        (set `self.LeftGripY` 0.0)
        (set `self.LeftGripZ` 1.4)"""
new = """        (set `self.LeftHandIK` 1.0)
        (set `self.LeftGripX` 1.0)
        (set `self.LeftGripY` 0.0)
        (set `self.LeftGripZ` 1.4)"""
if old not in dsl:
    log("shotgun LeftGrip block missing")
    log(dsl[dsl.find("Slot 3"):dsl.find("Slot 3") + 800] if "Slot 3" in dsl else "no slot 3")
else:
    dsl = dsl.replace(old, new, 1)
    d.call_method("Write", (path, dsl, ""))
    check = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    log("char LeftGripX 1.0=" + str("(set `self.LeftGripX` 1.0)" in check and "(set `self.LeftGripX` 14.0)" not in check))
    log("compile=" + str(u.BlueprintEditorLibrary.compile_blueprint(bp)))
    u.EditorAssetLibrary.save_loaded_asset(bp, False)
log("done")
