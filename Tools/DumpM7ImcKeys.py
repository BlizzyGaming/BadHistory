"""Print Enhanced Input key names for default and combat mapping contexts."""
import unreal as u

def log(msg):
    u.log("M7KEY " + str(msg))

for path in ["/Game/Input/IMC_Default", "/Game/Combat/Input/IMC_Combat"]:
    imc = u.EditorAssetLibrary.load_asset(path)
    mappings = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
    log(path + " count=" + str(len(mappings)))
    for m in mappings:
        action = m.get_editor_property("action")
        key = m.get_editor_property("key")
        name = None
        for prop in ["key_name", "KeyName"]:
            try:
                name = key.get_editor_property(prop)
                break
            except Exception:
                pass
        if name is None:
            try:
                name = key.get_editor_property("key_name")
            except Exception:
                name = str(key)
        log("  " + str(action.get_name() if action else None) + " -> " + str(name))
log("done")
