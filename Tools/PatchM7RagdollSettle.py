"""Reduce ragdoll sliding and help bodies settle after the death animation."""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
a = u.EditorAssetLibrary
b = u.BlueprintEditorLibrary


def log(msg):
    u.log("M7RS " + str(msg))


def patch(path):
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    old = """      (`PrimitiveComponent.SetLinearDamping` (`self.Mesh`) 0.7)
      (`PrimitiveComponent.SetAngularDamping` (`self.Mesh`) 1.6)
      (`PrimitiveComponent.WakeAllRigidBodies` (`self.Mesh`))"""
    new = """      (`PrimitiveComponent.SetLinearDamping` (`self.Mesh`) 1.8)
      (`PrimitiveComponent.SetAngularDamping` (`self.Mesh`) 3.2)
      (`SkeletalMeshComponent.SetAllBodiesPhysicsBlendWeight` (`self.Mesh`) 1.0 false)
      (`PrimitiveComponent.SetAllPhysicsLinearVelocity` (`self.Mesh`) (0.0 0.0 0.0) false)
      (`PrimitiveComponent.SetAllPhysicsAngularVelocityInDegrees` (`self.Mesh`) (0.0 0.0 0.0) false)
      (`PrimitiveComponent.WakeAllRigidBodies` (`self.Mesh`))"""
    if "SetAllPhysicsLinearVelocity" in dsl:
        log(path + " already settled")
        return
    if old not in dsl:
        raise RuntimeError("missing ragdoll snippet " + path)
    dsl = dsl.replace(old, new)
    (out / (path.split("/")[-1] + "_m7rs_src.txt")).write_text(dsl, encoding="utf8")
    bp = a.load_asset(path)
    result = d.call_method("Write", (path, dsl, ""))
    canonical = result.get_editor_property("dsl") or d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_m7rs.txt")).write_text(canonical, encoding="utf8")
    status = b.compile_blueprint(bp)
    if not a.save_loaded_asset(bp, False):
        raise RuntimeError("save failed " + path)
    log(path + " compile=" + str(status) + " len=" + str(len(canonical)))
    if not status:
        raise RuntimeError("compile failed " + path)


patch("/Game/Pedestrians/BP_Pedestrian")
patch("/Game/Combat/BP_HostileNPC")
log("done")
