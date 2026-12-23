"""Remove leftover WalkerQA map files after editor asset deletion."""
import os
import unreal as u

a = u.EditorAssetLibrary
folder = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Content\Developers\WalkerQA"
for name in ["Play", "Talk", "Horn", "TEMP_Play", "TEMP_Talk", "TEMP_Horn"]:
    path = "/Game/Developers/WalkerQA/" + name
    exists = a.does_asset_exist(path)
    u.log("CLEAN2 asset " + path + " exists=" + str(exists))
    if exists:
        u.log("CLEAN2 delete " + str(a.delete_asset(path)))

if os.path.isdir(folder):
    for fname in os.listdir(folder):
        full = os.path.join(folder, fname)
        try:
            os.remove(full)
            u.log("CLEAN2 removed file " + fname)
        except Exception as exc:
            u.log("CLEAN2 file fail " + fname + " " + repr(exc))
    try:
        os.rmdir(folder)
        u.log("CLEAN2 removed WalkerQA folder")
    except Exception as exc:
        u.log("CLEAN2 folder fail " + repr(exc))
