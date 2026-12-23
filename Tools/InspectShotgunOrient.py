import bpy
from mathutils import Vector
from pathlib import Path

src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\shotgun870\Shotgun.blend")
bpy.ops.wm.open_mainfile(filepath=str(src))
for obj in bpy.data.objects:
    print("OBJ", obj.name, obj.type, "loc", tuple(obj.location), "rot", tuple(obj.rotation_euler), "scale", tuple(obj.scale))
    if obj.type != "MESH":
        continue
    mesh = obj.data
    coords = [obj.matrix_world @ v.co for v in mesh.vertices]
    xs = [c.x for c in coords]
    ys = [c.y for c in coords]
    zs = [c.z for c in coords]
    print("  bounds x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
    # Sample extreme verts on longest axis
    axis = "y" if (max(ys) - min(ys)) >= (max(xs) - min(xs)) else "x"
    print("  longest", axis)
    if axis == "y":
        low = min(coords, key=lambda c: c.y)
        high = max(coords, key=lambda c: c.y)
    else:
        low = min(coords, key=lambda c: c.x)
        high = max(coords, key=lambda c: c.x)
    print("  low", tuple(low), "high", tuple(high))
    # Average Z of verts near each end to guess stock vs barrel
    if axis == "y":
        low_pts = [c for c in coords if c.y < min(ys) + 4]
        high_pts = [c for c in coords if c.y > max(ys) - 4]
    else:
        low_pts = [c for c in coords if c.x < min(xs) + 4]
        high_pts = [c for c in coords if c.x > max(xs) - 4]
    def avg(pts):
        n = max(len(pts), 1)
        return (sum(p.x for p in pts) / n, sum(p.y for p in pts) / n, sum(p.z for p in pts) / n, len(pts))
    print("  lowavg", avg(low_pts), "highavg", avg(high_pts))
