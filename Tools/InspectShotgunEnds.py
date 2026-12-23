import bpy
from pathlib import Path

src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\shotgun870\Shotgun.blend")
bpy.ops.wm.open_mainfile(filepath=str(src))
obj = bpy.data.objects["Cube"]
coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
ys = [c.y for c in coords]
ymin, ymax = min(ys), max(ys)
print("ymin", ymin, "ymax", ymax)

def stats(pts, label):
    zs = [p.z for p in pts]
    xs = [p.x for p in pts]
    print(label, "n", len(pts), "z", min(zs), max(zs), "spanz", max(zs)-min(zs), "spanx", max(xs)-min(xs), "avgz", sum(zs)/len(pts))

stats([c for c in coords if c.y < ymin + 0.04], "lowY")
stats([c for c in coords if c.y > ymax - 0.04], "highY")
# material per end
mesh = obj.data
print("mats", [s.material.name if s.material else None for s in obj.material_slots])
for poly in mesh.polygons:
    pass
low_mats = {}
high_mats = {}
for poly in mesh.polygons:
    ys_p = [(obj.matrix_world @ mesh.vertices[i].co).y for i in poly.vertices]
    avg = sum(ys_p)/len(ys_p)
    name = obj.material_slots[poly.material_index].material.name if obj.material_slots[poly.material_index].material else "?"
    if avg < ymin + 0.08:
        low_mats[name] = low_mats.get(name, 0) + 1
    if avg > ymax - 0.08:
        high_mats[name] = high_mats.get(name, 0) + 1
print("low mats", low_mats)
print("high mats", high_mats)
