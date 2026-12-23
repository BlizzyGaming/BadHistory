"""Sample PIE spheres, NPCs, traffic, and on-foot camera. Does not stop play."""
import unreal as u

def log(msg):
    u.log("CAMPIE " + str(msg)[:1000])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    raise RuntimeError("no PIE world")

ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
car_cls = u.load_class(None, "/Game/Traffic/BP_TrafficCar.BP_TrafficCar_C")
silver_cls = u.load_class(None, "/Game/Vehicles/BP_Silverline.BP_Silverline_C")
light_cls = u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C")
lane_cls = u.load_class(None, "/Game/Traffic/BP_TrafficLane.BP_TrafficLane_C")
stop_cls = u.load_class(None, "/Game/Traffic/BP_StopSign.BP_StopSign_C")
mgr_cls = u.load_class(None, "/Game/Traffic/BP_TrafficManager.BP_TrafficManager_C")

peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
cars = list(u.GameplayStatics.get_all_actors_of_class(world, car_cls))
silvers = list(u.GameplayStatics.get_all_actors_of_class(world, silver_cls))
lights = list(u.GameplayStatics.get_all_actors_of_class(world, light_cls))
lanes = list(u.GameplayStatics.get_all_actors_of_class(world, lane_cls))
stops = list(u.GameplayStatics.get_all_actors_of_class(world, stop_cls))
mgrs = list(u.GameplayStatics.get_all_actors_of_class(world, mgr_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)
log("counts peds=" + str(len(peds)) + " cars=" + str(len(cars)) + " silver=" + str(len(silvers)) + " lights=" + str(len(lights)) + " lanes=" + str(len(lanes)) + " stops=" + str(len(stops)) + " mgr=" + str(len(mgrs)))
log("pawn=" + str(player.get_class().get_name() if player else None))

visible_gray = 0
hidden_lamps = 0
for i, light in enumerate(lights):
    phase = light.get_editor_property("phase")
    debug = light.get_editor_property("debug_visuals")
    lamp = None
    try:
        lamp = light.get_editor_property("lamp_mesh")
    except Exception as exc:
        log("LIGHT lamp FAIL " + repr(exc))
    vis = None
    mesh_name = None
    mat_name = None
    if lamp:
        vis = lamp.is_visible()
        mesh = lamp.static_mesh
        mesh_name = mesh.get_name() if mesh else None
        mat = lamp.get_material(0)
        mat_name = mat.get_name() if mat else "None"
        if vis:
            visible_gray += 1
        else:
            hidden_lamps += 1
    log("LIGHT " + str(i) + " phase=" + str(phase) + " debug=" + str(debug) + " vis=" + str(vis) + " mesh=" + str(mesh_name) + " mat=" + str(mat_name) + " loc=" + str(light.get_actor_location()))
log("LIGHTSUMMARY visible=" + str(visible_gray) + " hidden=" + str(hidden_lamps))

# Any other visible unmaterialed spheres
other_gray = 0
for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
    try:
        comps = actor.get_components_by_class(u.StaticMeshComponent)
    except Exception:
        continue
    for smc in comps:
        mesh = smc.static_mesh
        if not mesh or mesh.get_name() != "Sphere":
            continue
        if not smc.is_visible():
            continue
        mat = smc.get_material(0)
        mat_name = mat.get_name() if mat else "None"
        label = actor.get_actor_label() if hasattr(actor, "get_actor_label") else actor.get_name()
        if mat_name in ("None", "WorldGridMaterial", "DefaultMaterial", "BasicShapeMaterial") or "Grid" in mat_name:
            other_gray += 1
            log("GRAY " + actor.get_class().get_name() + " " + label + " mat=" + mat_name + " loc=" + str(actor.get_actor_location()))
log("OTHERGRAY " + str(other_gray))

moving = idle = should_match = mismatch = anim_ok = talking = reacting = running = 0
for i, ped in enumerate(peds):
    mesh = ped.get_editor_property("mesh")
    vel = ped.get_velocity()
    speed = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    anim = mesh.get_anim_instance()
    gs = anim.get_editor_property("ground_speed") if anim else None
    sm = anim.get_editor_property("should_move") if anim else None
    anim_name = anim.get_class().get_name() if anim else None
    if anim_name and "NPCLocomotion" in anim_name:
        anim_ok += 1
    if speed > 8.0:
        moving += 1
    else:
        idle += 1
    if speed > 220.0:
        running += 1
    expect = speed > 8.0
    if (sm is True and expect) or (sm is False and not expect):
        should_match += 1
    else:
        mismatch += 1
    try:
        if ped.get_editor_property("talking"):
            talking += 1
    except Exception:
        pass
    try:
        if int(ped.get_editor_property("reaction_code")) > 0:
            reacting += 1
    except Exception:
        pass
    if i < 8:
        log("PED " + str(i) + " speed=" + str(round(speed, 1)) + " gs=" + str(None if gs is None else round(float(gs), 1)) + " should=" + str(sm) + " anim=" + str(anim_name) + " react=" + str(ped.get_editor_property("reaction_code")))
log("PEDSUMMARY moving=" + str(moving) + " idle=" + str(idle) + " run=" + str(running) + " anim=" + str(anim_ok) + " match=" + str(should_match) + " mismatch=" + str(mismatch) + " talk=" + str(talking) + " react=" + str(reacting))

seated = 0
for i, car in enumerate(cars[:8]):
    comps = car.get_components_by_class(u.SkeletalMeshComponent)
    drivers = [comp for comp in comps if comp.get_name() != "VehicleMesh" and comp.get_name() != "Mesh"]
    speed = (car.get_velocity().x ** 2 + car.get_velocity().y ** 2) ** 0.5
    log("CAR " + str(i) + " speed=" + str(round(speed, 1)) + " loc=" + str(car.get_actor_location()) + " drivers=" + str(len(drivers)))
    for driver in drivers:
        rel = driver.get_editor_property("relative_location")
        rot = driver.get_editor_property("relative_rotation")
        head = None
        try:
            head = driver.get_socket_location("head")
        except Exception:
            pass
        playing = driver.is_playing()
        log("  DRIVER rel=" + str(rel) + " rot=" + str(rot) + " playing=" + str(playing) + " head=" + str(head) + " carz=" + str(round(car.get_actor_location().z, 1)))
        if playing and rel.z < 40.0:
            seated += 1
log("SEATED " + str(seated))

if player and player.get_class().get_name().startswith("BP_ThirdPersonCharacter"):
    pmesh = player.get_editor_property("mesh")
    log("PLAYER anim=" + str(pmesh.get_editor_property("anim_class")))
    before = pc.get_control_rotation()
    pc.set_control_rotation(u.Rotator(before.pitch + 12.0, before.yaw + 25.0, 0.0))
    after = pc.get_control_rotation()
    log("FOOTLOOK before=" + str(before) + " after=" + str(after))
    pc.set_control_rotation(before)

# Probe vehicle camera and input APIs without claiming a drive yet
if silvers:
    car = silvers[0]
    log("SILVER loc=" + str(car.get_actor_location()) + " can_enter=" + str(car.get_editor_property("can_enter")))
    arm = None
    try:
        arm = car.get_editor_property("back_spring_arm")
    except Exception as exc:
        log("ARM FAIL " + repr(exc))
    if arm:
        log("ARM rot=" + str(arm.get_editor_property("relative_rotation")) + " inherit_pitch=" + str(arm.get_editor_property("inherit_pitch")) + " use_pawn_control_rotation=" + str(arm.get_editor_property("use_pawn_control_rotation")) + " collision=" + str(arm.get_editor_property("do_collision_test")))

log("PC methods inject=" + str([n for n in dir(pc) if "inject" in n.lower() or "input" in n.lower()][:40]))
try:
    subsystem = u.get_engine_subsystem(u.EnhancedInputLocalPlayerSubsystem) if hasattr(u, "EnhancedInputLocalPlayerSubsystem") else None
except Exception:
    subsystem = None
log("HAS EnhancedInputLocalPlayerSubsystem=" + str(hasattr(u, "EnhancedInputLocalPlayerSubsystem")))
if hasattr(u, "EnhancedInputLocalPlayerSubsystem"):
    log("EIS " + ",".join([n for n in dir(u.EnhancedInputLocalPlayerSubsystem) if "inject" in n.lower() or "input" in n.lower() or "mapping" in n.lower()][:40]))

try:
    path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\CamFixStreet.png"
    u.AutomationLibrary.take_high_res_screenshot(1920, 1080, path)
    log("SHOT " + path)
except Exception as exc:
    log("SHOT FAIL " + repr(exc))
log("done")
