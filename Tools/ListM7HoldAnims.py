"""List available pistol, rifle, and shotgun hold animations."""
import unreal as u

def log(msg):
    u.log("M7LA " + str(msg))

roots = [
    "/Game/Characters/Mannequins/Anims/Pistol",
    "/Game/Characters/Mannequins/Anims/Rifle",
    "/Game/Characters/Mannequins/Anims",
]
for root in roots:
    assets = u.EditorAssetLibrary.list_assets(root, True, False)
    for path in assets:
        name = path.split("/")[-1]
        low = name.lower()
        if any(k in low for k in ("idle", "walk", "jog", "ads", "aim", "hold", "equip", "reload", "fire", "shotgun")):
            log(path)
log("done")
