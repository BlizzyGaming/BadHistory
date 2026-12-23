"""Dump vehicle look mappings and live pawn camera graph."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("LOOK " + str(msg)[:1200])


def dump_look(path):
    imc = a.load_asset(path)
    data = imc.get_editor_property("default_key_mappings")
    mappings = data.get_editor_property("mappings")
    for mapping in mappings:
        action = mapping.get_editor_property("action")
        key = mapping.get_editor_property("key")
        name = action.get_name() if action else "None"
        if "Look" in name or "Mouse" in str(key) or "Thumbstick" in str(key) or "Gamepad" in str(key):
            key_name = ""
            try:
                key_name = str(key.get_editor_property("key_name"))
            except Exception:
                key_name = str(key)
            log(path.split("/")[-1] + " " + name + " <- " + key_name + " mods=" + str(mapping.get_editor_property("modifiers")))


dump_look("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook")
dump_look("/Game/VehicleTemplate/Input/IMC_Vehicle_Default")

pawn = d.call_method("Read", ("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase", "", False)).get_editor_property("dsl")
(out / "BP_VehicleAdvPawnBase_cam.txt").write_text(pawn or "", encoding="utf8")
log("pawn len=" + str(len(pawn or "")))
log("has LookPitch=" + str("LookPitch" in (pawn or "")))
log("has IA_LookAround=" + str("IA_LookAround" in (pawn or "")))

light = d.call_method("Read", ("/Game/Traffic/BP_TrafficLight", "", False)).get_editor_property("dsl")
(out / "BP_TrafficLight_cam.txt").write_text(light or "", encoding="utf8")
log("light=" + (light or "").replace("\n", " | "))

mgr = d.call_method("Read", ("/Game/Traffic/BP_TrafficManager", "", False)).get_editor_property("dsl")
(out / "BP_TrafficManager_cam.txt").write_text(mgr or "", encoding="utf8")
log("mgr lights=" + str(mgr.count("BP_TrafficLight")))
log("done")
