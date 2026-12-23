import bpy
from pathlib import Path

ROOT = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads")
OUT = ROOT / "combined"
OUT.mkdir(parents=True, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def join_and_export(dst):
    meshes = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError("no selected meshes for " + str(dst))
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    print("joined", joined.name, "verts", len(joined.data.vertices), "polys", len(joined.data.polygons))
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


def export_named(src, dst, names):
    reset()
    bpy.ops.wm.open_mainfile(filepath=str(src))
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        keep = obj.type == "MESH" and obj.name in names
        obj.select_set(keep)
        if keep:
            obj.hide_set(False)
            obj.hide_viewport = False
            print("keep", obj.name, len(obj.data.vertices))
    join_and_export(dst)


export_named(
    ROOT / "pistol" / "Pistol_Preview.blend",
    OUT / "SM_M1911.fbx",
    {"Pistol_Barrel", "Pistol_Frame", "Pistol_Hammer", "Pistol_Magazine", "Pistol_Slide", "Pistol_Slide4", "Pistol_Trigger"},
)
export_named(
    ROOT / "revolver" / "RevolverPreview.blend",
    OUT / "SM_Revolver.fbx",
    {"Hammer", "LOW_CHamberLock", "LOW_CHamberRotate", "REV_Cylinder", "REV_Frame", "REV_Handle", "REV_Trigger"},
)

reset()
bpy.ops.import_scene.fbx(filepath=str(ROOT / "ak" / "FBX" / "AK.fbx"))
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.data.objects:
    keep = obj.type == "MESH" and obj.name.split(".")[0] in {"AK", "Bolt", "Lock", "Magazine", "Trigger"}
    obj.select_set(keep)
    if keep:
        print("keep ak", obj.name, len(obj.data.vertices))
join_and_export(OUT / "SM_Rifle.fbx")
