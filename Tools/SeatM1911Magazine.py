"""Move the loose magazine island from the import's display layout into the grip."""
import unreal as u
from collections import defaultdict
import math

assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
a = u.EditorAssetLibrary
mesh = a.load_asset("/Game/Combat/Weapons/Meshes/SM_M1911")
geo = u.GeometryScript_AssetUtils
d, status = geo.copy_mesh_from_static_mesh(mesh,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
assert status == u.GeometryScriptOutcomePins.SUCCESS
angle = math.radians(28)
c,s = math.cos(angle),math.sin(angle)
parts = [defaultdict(list),defaultdict(list)]
loose = []
for i in range(d.get_vertex_count()):
    v,ok = d.get_vertex_position(i)
    assert ok and (v.y < -5 or v.y > -2)
    x,z = c*v.x-s*v.z,s*v.x+c*v.z
    parts[int(v.y < -5)][math.floor(z)].append((x,v.y,z))
    if v.y < -5:
        loose.append((i,x,v.y,z))
def bounds(points):
    return [(round(min(axis),2),round(max(axis),2)) for axis in zip(*points)]
for part in parts:
    u.log("ARMMAG "+str(bounds([v for section in part.values() for v in section]))+" "+str([(z,bounds(section)[0]) for z,section in sorted(part.items())]))
u.log("ARMMAG "+str((mesh.get_num_lods(),mesh.get_material(0),d.get_triangle_count())))
assert mesh.get_num_lods()==1 and d.get_triangle_count()==2243 and loose
material = mesh.get_material(0)
before = {n:mesh.find_socket(n).get_editor_property("relative_location") for n in ("Grip","Muzzle","LeftGrip")}
# Imported loose part is tilted back 21 degrees; the grip tilts forward 22.
# Pivot at the baseplate midpoint, just below the sloped grip heel.
ca,sa = math.cos(math.radians(43)),math.sin(math.radians(43))
for i,x,y,z in loose:
    x,z = x+1.02,z+0.52
    x,z = ca*x+sa*z-8.72,ca*z-sa*x-2.45
    _,ok = d.set_vertex_position(i,u.Vector(c*x+s*z,y+8.195,c*z-s*x),True)
    assert ok
with u.ScopedEditorTransaction("Seat loose M1911 magazine"):
    mesh.modify()
    _,status = geo.copy_mesh_to_static_mesh(d,mesh,u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD())
    assert status == u.GeometryScriptOutcomePins.SUCCESS
    assert mesh.get_material(0)==material
    assert all(mesh.find_socket(n).get_editor_property("relative_location")==v for n,v in before.items())
    assert a.save_loaded_asset(mesh,False)
u.log("ARMMAG seated "+str(len(loose)))
