"""Sample component-space walk bones and a fleeing pedestrian."""
import unreal as u

def log(msg):
    u.log("PIES4 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
log("peds=" + str(len(peds)))

for i, ped in enumerate(peds):
    mesh = ped.get_editor_property("mesh")
    vel = ped.get_velocity()
    speed = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    react = int(ped.get_editor_property("reaction_code"))
    anim = mesh.get_anim_instance()
    sm = anim.get_editor_property("should_move") if anim else None
    gs = anim.get_editor_property("ground_speed") if anim else None
    foot = mesh.get_socket_transform("foot_l", u.RelativeTransformSpace.RTS_ACTOR)
    loc = foot.translation
    if speed > 40.0 or react > 0 or i < 3:
        log(
            "PED "
            + str(i)
            + " speed="
            + str(round(speed, 1))
            + " gs="
            + str(None if gs is None else round(float(gs), 1))
            + " should="
            + str(sm)
            + " react="
            + str(react)
            + " talking="
            + str(ped.get_editor_property("talking"))
            + " footActor=("
            + str(round(loc.x, 1))
            + ","
            + str(round(loc.y, 1))
            + ","
            + str(round(loc.z, 1))
            + ")"
        )
log("done")
