"""UE editor, saved Strip76 products only. Import surface library before the building kit."""
import unreal as u
import json,sys
from pathlib import Path

root="/Game/LasVegas/Strip76"
cache=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"Strip76"
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
ed=u.MaterialEditingLibrary
def log(*args):
    u.log("S76 "+" ".join(map(str,args)))

def fetch(stem,ext,folder,refresh=False):
    path=folder+"/"+stem
    if not refresh and assets.does_asset_exist(path):
        return assets.load_asset(path)
    src=cache/(stem+"."+ext)
    assert src.is_file(),src
    task=u.AssetImportTask()
    task.filename=str(src)
    task.destination_name=stem
    task.destination_path=folder
    task.replace_existing=True
    task.automated=True
    task.save=False
    if ext=="fbx":
        opts=u.FbxImportUI()
        opts.import_mesh=True
        opts.import_materials=False
        opts.import_textures=False
        opts.import_as_skeletal=False
        opts.static_mesh_import_data.combine_meshes=True
        opts.static_mesh_import_data.auto_generate_collision=False
        opts.static_mesh_import_data.generate_lightmap_u_vs=False
        task.options=opts
    tools.import_asset_tasks([task])
    results=task.get_objects()
    obj=next((x for x in results if isinstance(x,(u.StaticMesh,u.Texture2D))),None)
    assert obj and obj.get_name()==stem,(path,str(results))
    return obj

def mesh(name,data,refresh=False):
    obj=fetch("SM_"+name,"fbx",root+"/Meshes",refresh)
    slots=[str(s.material_slot_name) for s in obj.static_materials]
    log(name,"bounds",obj.get_bounding_box(),"slots",slots)
    materials=list(obj.static_materials)
    for i,slot in enumerate(slots):
        mat=root+"/Materials/MI_"+slot
        if name!="Probe":
            assert assets.does_asset_exist(mat),slot
            materials[i].set_editor_property("material_interface",assets.load_asset(mat))
    obj.set_editor_property("static_materials",materials)
    body=obj.get_editor_property("body_setup")
    body.set_editor_property("collision_trace_flag",u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    obj.modify()
    assert assets.save_loaded_asset(obj,False)
    return obj

if __name__=="__main__":
    if globals().get("probe"):
        mesh("Probe",{},True)
    else:
        data=json.loads((cache/globals().get("manifest","district.json")).read_text())
        for name,spec in data["assets"].items():
            if assets.does_asset_exist(root+"/Meshes/SM_"+name) and name not in globals().get("rebuild",[]): continue
            mesh(name,spec,name in globals().get("rebuild",[]))
    log("mesh import complete")
