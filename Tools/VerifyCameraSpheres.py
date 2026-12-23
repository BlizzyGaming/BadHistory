"""Verify camera pitch and hidden traffic-light visuals after the fix."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))


def log(msg):
    u.log("CAMVER " + str(msg)[:1200])


def mapped(path, action_name):
    imc = a.load_asset(path)
    found = []
    data = imc.get_editor_property("default_key_mappings")
    for mapping in data.get_editor_property("mappings"):
        action = mapping.get_editor_property("action")
        if action and action.get_name() == action_name:
            key = mapping.get_editor_property("key")
            try:
                found.append(str(key.get_editor_property("key_name")))
            except Exception:
                found.append(str(key))
    return found


log("pitch exists=" + str(a.does_asset_exist("/Game/VehicleTemplate/Input/Actions/IA_LookPitch")))
log("mouse look=" + str(mapped("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook", "IA_LookAround")))
log("mouse pitch=" + str(mapped("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook", "IA_LookPitch")))
log("pad look=" + str(mapped("/Game/VehicleTemplate/Input/IMC_Vehicle_Default", "IA_LookAround")))
log("pad pitch=" + str(mapped("/Game/VehicleTemplate/Input/IMC_Vehicle_Default", "IA_LookPitch")))

pawn = d.call_method("Read", ("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase", "", False)).get_editor_property("dsl")
(out / "BP_VehicleAdvPawnBase_camfix_live.txt").write_text(pawn or "", encoding="utf8")
log("pawn LookPitch=" + str("IA_LookPitch" in (pawn or "")))
log("pawn clamp=" + str("LookPitchMin" in (pawn or "") and "FClamp" in (pawn or "")))
log("pawn interp pitch=" + str("FInterpTo` _relativerotation_pitch" in (pawn or "") or "FInterpTo _relativerotation_pitch" in (pawn or "")))

light = d.call_method("Read", ("/Game/Traffic/BP_TrafficLight", "", False)).get_editor_property("dsl")
(out / "BP_TrafficLight_camfix_live.txt").write_text(light or "", encoding="utf8")
log("light hide=" + str("DebugVisuals" in (light or "") and "SetVisibility" in (light or "")))
log("light phase=" + str("CycleNS" in (light or "")))

mgr = d.call_method("Read", ("/Game/Traffic/BP_TrafficManager", "", False)).get_editor_property("dsl")
(out / "BP_TrafficManager_camfix_live.txt").write_text(mgr or "", encoding="utf8")
log("mgr len=" + str(len(mgr or "")))
log("mgr debug sets=" + str((mgr or "").count("DebugVisuals")))
log("mgr lights=" + str((mgr or "").count("BP_TrafficLight")))
log("mgr lanes=" + str((mgr or "").count("BP_TrafficLane")))

pawn_cdo = u.get_default_object(a.load_blueprint_class("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase"))
log("pitch min=" + str(pawn_cdo.get_editor_property("look_pitch_min")) + " max=" + str(pawn_cdo.get_editor_property("look_pitch_max")))
light_cdo = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficLight"))
log("light debug=" + str(light_cdo.get_editor_property("debug_visuals")))
mgr_cdo = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficManager"))
log("mgr debug=" + str(mgr_cdo.get_editor_property("debug_visuals")))
log("done")
