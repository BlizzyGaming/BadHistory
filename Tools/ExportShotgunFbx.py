import bpy
from pathlib import Path

src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\shotgun870\Shotgun.blend")
dst = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\shotgun870\SM_Shotgun_870.fbx")
tex_dir = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\shotgun870")

bpy.ops.wm.open_mainfile(filepath=str(src))
for img in bpy.data.images:
    print("image", img.name, img.size[:] if img.size else None, img.filepath)
    if img.name.lower().endswith((".jpg", ".png", ".tga")) or "870" in img.name.lower() or "shot" in img.name.lower():
        out = tex_dir / (img.name if "." in img.name else img.name + ".png")
        try:
            img.filepath_raw = str(out)
            img.save()
            print("saved", out, out.exists(), out.stat().st_size if out.exists() else 0)
        except Exception as exc:
            print("save fail", img.name, exc)

for obj in bpy.data.objects:
    if obj.type == "MESH":
        print("mesh", obj.name, "verts", len(obj.data.vertices), "polys", len(obj.data.polygons), "mats", [s.material.name if s.material else None for s in obj.material_slots])
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
    else:
        obj.select_set(False)

bpy.ops.export_scene.fbx(
    filepath=str(dst),
    use_selection=True,
    apply_scale_options="FBX_SCALE_ALL",
    bake_space_transform=True,
    object_types={"MESH"},
    mesh_smooth_type="FACE",
    add_leaf_bones=False,
    path_mode="COPY",
    embed_textures=True,
)
print("exported", dst, dst.exists(), dst.stat().st_size if dst.exists() else 0)
