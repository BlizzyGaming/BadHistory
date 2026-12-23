import bpy
from math import radians
from pathlib import Path

src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\shotgun870\Shotgun.blend")
dst = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\combined\SM_Shotgun.fbx")
dst.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=str(src))
obj = bpy.data.objects["Cube"]
# Muzzle is +Y. Rotate so muzzle points +X, matching the other firearms.
obj.rotation_euler[2] = radians(-90.0)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
xs = [c.x for c in coords]
ys = [c.y for c in coords]
zs = [c.z for c in coords]
print("reoriented bounds x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
low = [c for c in coords if c.x < min(xs) + 0.04]
high = [c for c in coords if c.x > max(xs) - 0.04]
print("lowX n", len(low), "highX n", len(high))

for other in bpy.data.objects:
    other.select_set(other == obj)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.fbx(
    filepath=str(dst),
    use_selection=True,
    apply_scale_options="FBX_SCALE_ALL",
    bake_space_transform=True,
    object_types={"MESH"},
    mesh_smooth_type="FACE",
    add_leaf_bones=False,
    path_mode="COPY",
    embed_textures=False,
)
print("exported", dst, dst.exists(), dst.stat().st_size if dst.exists() else 0)
