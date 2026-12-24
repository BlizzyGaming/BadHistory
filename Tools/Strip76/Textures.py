"""UE 5.9 texture import, safe to resume, no modifications outside Strip76."""
import runpy
from pathlib import Path
import unreal as u
kit=runpy.run_path(str(Path(__file__).with_name("Import.py")))
assets,root,cache=kit["assets"],kit["root"],kit["cache"]
for src in sorted(cache.glob("T_*_?.png")):
    name=src.stem
    folder=root+"/Textures"
    if assets.does_asset_exist(folder+"/"+name): continue
    t=kit["fetch"](name,"png",folder)
    if name.endswith("_N"):
        t.set_editor_property("compression_settings",u.TextureCompressionSettings.TC_NORMALMAP)
    if name.endswith("_R"):
        t.set_editor_property("compression_settings",u.TextureCompressionSettings.TC_MASKS)
    t.set_editor_property("srgb",name.endswith(("_D","_E")))
    assert assets.save_loaded_asset(t,False)
    kit["log"]("imported",name)
kit["log"]("textures complete")
