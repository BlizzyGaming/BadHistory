"""Sample reactions after the nearby car, restore lights, and inspect talk input."""
import unreal as u

def log(msg):
    u.log("REG3 " + str(msg)[:1100])

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
light_cls = u.load_class(None, "/Game/Traffic/BP_TrafficLight.BP_TrafficLight_C")
pop_cls = u.load_class(None, "/Game/Pedestrians/BP_Population.BP_Population_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
lights = list(u.GameplayStatics.get_all_actors_of_class(world, light_cls))
pops = list(u.GameplayStatics.get_all_actors_of_class(world, pop_cls))
player = u.GameplayStatics.get_player_pawn(world, 0)
pc = u.GameplayStatics.get_player_controller(world, 0)

hidden = 0
for light in lights:
    lamp = light.get_editor_property("lamp_mesh")
    vis = lamp.is_visible() if lamp else None
    if not vis:
        hidden += 1
    log("LIGHT debug=" + str(light.get_editor_property("debug_visuals")) + " vis=" + str(vis))
log("hidden=" + str(hidden))

react = run = talk = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    code = int(ped.get_editor_property("reaction_code"))
    if code > 0:
        react += 1
        log("REACT code=" + str(code) + " speed=" + str(round(speed, 1)) + " should_speed=" + str(round(speed, 1)))
    if speed > 220.0:
        run += 1
    if ped.get_editor_property("talking"):
        talk += 1
log("react=" + str(react) + " run=" + str(run) + " talk=" + str(talk) + " peds=" + str(len(peds)))

if pops:
    pop = pops[0]
    log("POP props=" + ",".join([n for n in dir(pop) if "talk" in n.lower() or "prompt" in n.lower() or "caption" in n.lower()][:30]))
    for name in ["caption", "speaker", "prompt"]:
        try:
            log("POP " + name + "=" + str(pop.get_editor_property(name)))
        except Exception as exc:
            log("POP " + name + " FAIL " + repr(exc))

# Try to start a conversation if an arrived pedestrian is nearby.
if peds and player:
    arrived = [ped for ped in peds if ped.get_editor_property("arrived")]
    if arrived:
        ped = min(arrived, key=lambda actor: (actor.get_actor_location() - player.get_actor_location()).length())
        player.set_actor_location(ped.get_actor_location() + u.Vector(150.0, 0.0, 0.0), False, True)
        log("near arrived dist=" + str(round((ped.get_actor_location() - player.get_actor_location()).length(), 1)))
        try:
            log("E down=" + str(pc.is_input_key_down(u.Key("E"))))
        except Exception as exc:
            log("E check FAIL " + repr(exc))

log("done")
