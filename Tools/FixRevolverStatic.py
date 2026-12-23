import unreal as u

a = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
src = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\combined\SM_Revolver.fbx"

# Remove the accidental skeletal import so the name can be reused as a static mesh.
for path in [
    "/Game/Combat/Weapons/Meshes/SM_Revolver",
    "/Game/Combat/Weapons/Meshes/SM_Revolver_Skeleton",
    "/Game/Combat/Weapons/Meshes/SM_Revolver_PhysicsAsset",
]:
    if a.does_asset_exist(path):
        a.delete_asset(path)
        u.log("M7R deleted " + path)

task = u.AssetImportTask()
task.filename = src
task.destination_path = "/Game/Combat/Weapons/Meshes"
task.destination_name = "SM_Revolver"
task.replace_existing = True
task.automated = True
task.save = True
options = u.FbxImportUI()
options.set_editor_property("import_mesh", True)
options.set_editor_property("import_as_skeletal", False)
options.set_editor_property("import_animations", False)
options.set_editor_property("import_materials", False)
options.set_editor_property("import_textures", False)
try:
    options.set_editor_property("mesh_type_to_import", u.FBXImportType.FBXIT_STATIC_MESH)
except Exception as exc:
    u.log("M7R mesh type fail " + str(exc))
try:
    options.set_editor_property("original_import_type", u.FBXImportType.FBXIT_STATIC_MESH)
except Exception:
    pass
data = options.get_editor_property("static_mesh_import_data")
data.set_editor_property("combine_meshes", True)
task.options = options
tools.import_asset_tasks([task])
mesh = a.load_asset("/Game/Combat/Weapons/Meshes/SM_Revolver")
u.log("M7R revolver class=" + (mesh.get_class().get_name() if mesh else "none"))
if mesh and mesh.get_class().get_name() == "StaticMesh":
    mat = a.load_asset("/Game/Combat/Weapons/Materials/M_Revolver")
    mesh.set_material(0, mat)
    a.save_loaded_asset(mesh, False)
    bounds = mesh.get_bounds()
    u.log("M7R bounds " + str(bounds.origin) + " " + str(bounds.box_extent))
