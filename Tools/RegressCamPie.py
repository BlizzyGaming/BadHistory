"""Regression sample after camera and sphere fixes. Does not stop play."""
import unreal as u

def log(msg):
    u.log("REG " + str(msg)[:1100])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("no PIE world")

ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
light_cls = u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
lights = list(u.GameplayStatics.get_all_actors_of_class(world, light_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)) + " silver=" + str(len(silvers)) + " lights=" + str(len(lights)) + " pawn=" + str(player.get_class().get_name() if player else None))

hidden = 0
visible = 0
phases = []
for light in lights:
    lamp = light.get_editor_property("lamp_mesh")
    vis = lamp.is_visible() if lamp else None
    phases.append(int(light.get_editor_property("phase")))
    if vis:
        visible += 1
    else:
        hidden += 1
log("lights hidden=" + str(hidden) + " visible=" + str(visible) + " phases=" + str(phases))

gray = 0
for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
    try:
        comps = actor.get_components_by_class(u.StaticMeshComponent)
    except Exception:
        continue
    for smc in comps:
        mesh = smc.static_mesh
        if not mesh or mesh.get_name() != "Sphere" or not smc.is_visible():
            continue
        mat = smc.get_material(0)
        mat_name = mat.get_name() if mat else "None"
        if mat_name in ("None", "WorldGridMaterial", "DefaultMaterial", "BasicShapeMaterial"):
            gray += 1
            log("GRAY " + actor.get_class().get_name() + " " + mat_name)
log("gray=" + str(gray))

moving = idle = match = mismatch = anim_ok = react = talk = run = 0
for ped in peds:
    mesh = ped.get_editor_property("mesh")
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    anim = mesh.get_anim_instance()
    sm = anim.get_editor_property("should_move") if anim else None
    anim_name = anim.get_class().get_name() if anim else ""
    if "NPCLocomotion" in anim_name:
        anim_ok += 1
    if speed > 8.0:
        moving += 1
    else:
        idle += 1
    if speed > 220.0:
        run += 1
    if (sm is True and speed > 8.0) or (sm is False and speed <= 8.0):
        match += 1
    else:
        mismatch += 1
    if int(ped.get_editor_property("reaction_code")) > 0:
        react += 1
    if ped.get_editor_property("talking"):
        talk += 1
log("peds moving=" + str(moving) + " idle=" + str(idle) + " run=" + str(run) + " anim=" + str(anim_ok) + " match=" + str(match) + " mismatch=" + str(mismatch) + " react=" + str(react) + " talk=" + str(talk))

seated = 0
moving_cars = 0
for car in cars:
    speed = (car.get_velocity().x ** 2 + car.get_velocity().y ** 2) ** 0.5
    if speed > 20.0:
        moving_cars += 1
    comps = car.get_components_by_class(u.SkeletalMeshComponent)
    drivers = [comp for comp in comps if comp.get_name() not in ("VehicleMesh", "Mesh")]
    for driver in drivers:
        rel = driver.get_editor_property("relative_location")
        if driver.is_playing() and rel.z < 40.0:
            seated += 1
log("cars moving=" + str(moving_cars) + " seated=" + str(seated) + "/" + str(len(cars)))

if player and player.get_class().get_name().startswith("BP_ThirdPersonCharacter"):
    before = pc.get_control_rotation()
    # This build's Rotator constructor is roll, pitch, yaw.
    pc.set_control_rotation(u.Rotator(0.0, 18.0, 40.0))
    after = pc.get_control_rotation()
    log("footlook before=" + str(before) + " after=" + str(after))
    pc.set_control_rotation(before)

# Talk proximity check
if peds and player:
    ped = min(peds, key=lambda actor: (actor.get_actor_location() - player.get_actor_location()).length())
    dest = ped.get_actor_location() + u.Vector(160.0, 0.0, 0.0)
    player.set_actor_location(dest, False, True)
    dist = (ped.get_actor_location() - player.get_actor_location()).length()
    log("talknear dist=" + str(round(dist, 1)) + " talking=" + str(ped.get_editor_property("talking")) + " arrived=" + str(ped.get_editor_property("arrived")))

# Debug toggle check on one light, then restore
if lights:
    light = lights[0]
    light.set_editor_property("debug_visuals", True)
    log("debug on requested")

try:
    path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixRegress.png"
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
    log("SHOT " + path)
except Exception as exc:
    log("SHOT FAIL " + repr(exc))
log("done")
