"""Set the traffic-car driver seat yaw so mannequins face vehicle forward."""
import unreal as u

a = u.EditorAssetLibrary
path = "/Game/Traffic/BP_TrafficCar"
bp = a.load_asset(path)
cdo = u.get_default_object(a.load_blueprint_class(path))
cdo.modify()

# Unreal Python Rotator constructor is (roll, pitch, yaw) in this build.
candidates = [
    u.Rotator(0.0, 0.0, -90.0),
    u.Rotator(pitch=0.0, yaw=-90.0, roll=0.0),
]
for rot in candidates:
    cdo.set_editor_property("seat_rotation", rot)
    got = cdo.get_editor_property("seat_rotation")
    u.log("SEATROT try " + str(rot) + " -> " + str(got))
    if abs(got.yaw + 90.0) < 0.1 and abs(got.pitch) < 0.1 and abs(got.roll) < 0.1:
        break

got = cdo.get_editor_property("seat_rotation")
u.log("SEATROT final " + str(got))
assert a.save_loaded_asset(bp, False)
u.BlueprintEditorLibrary.compile_blueprint(bp)
u.log("SEATROT saved")
