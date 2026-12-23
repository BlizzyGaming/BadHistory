"""Read back the animation bug-fix graphs and defaults."""
import unreal as u
from pathlib import Path

a = u.EditorAssetLibrary
c = u.load_class(None, "/Script/BlueprintToolsets.BlueprintDslToolset")
d = u.get_default_object(c)
out = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved")


def log(msg):
    u.log("M6CHK " + str(msg))


for path in [
    "/Game/Pedestrians/ABP_NPCLocomotion",
    "/Game/Pedestrians/BP_Pedestrian",
    "/Game/Traffic/BP_TrafficCar",
    "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
]:
    dsl = d.call_method("Read", (path, "", False)).get_editor_property("dsl") or ""
    (out / (path.split("/")[-1] + "_m6chk.txt")).write_text(dsl, encoding="utf8")
    log(path + " len=" + str(len(dsl)))
    for token in ["ShouldMove", "GroundSpeed", "ABP_NPCLocomotion", "MM_DriverSit", "SeatOffset", "ReceiveBeginPlay", "GetCurrentAcceleration"]:
        log("  " + token + "=" + str(token in dsl))

car = u.get_default_object(a.load_blueprint_class("/Game/Traffic/BP_TrafficCar"))
log("seat_offset=" + str(car.get_editor_property("seat_offset")))
log("seat_rotation=" + str(car.get_editor_property("seat_rotation")))
log("seat_scale=" + str(car.get_editor_property("seat_scale")))
log("done")
