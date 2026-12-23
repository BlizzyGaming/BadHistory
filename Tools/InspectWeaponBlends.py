import bpy
from pathlib import Path

for src in [
    Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\pistol\Pistol_Preview.blend"),
    Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\revolver\RevolverPreview.blend"),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=str(src))
    print("FILE", src)
    for obj in bpy.data.objects:
        extra = ""
        if obj.type == "MESH":
            extra = " verts=" + str(len(obj.data.vertices)) + " mats=" + str([s.material.name if s.material else None for s in obj.material_slots])
        print(" ", obj.name, obj.type, extra)
