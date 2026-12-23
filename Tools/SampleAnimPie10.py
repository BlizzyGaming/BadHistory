"""Catch a pedestrian while fleeing above walk speed."""
import unreal as u

def log(msg):
    u.log("PIES10 " + str(msg))

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
peds = list(u.GameplayStatics.get_all_actors_of_class(world, ped_cls))
found = 0
for ped in peds:
    speed = (ped.get_velocity().x ** 2 + ped.get_velocity().y ** 2) ** 0.5
    react = int(ped.get_editor_property("reaction_code"))
    max_speed = ped.get_editor_property("character_movement").get_editor_property("max_walk_speed")
    anim = ped.get_editor_property("mesh").get_anim_instance()
    gs = float(anim.get_editor_property("ground_speed")) if anim else -1.0
    sm = anim.get_editor_property("should_move") if anim else None
    if speed > 220.0 or (react > 0 and speed > 8.0) or max_speed > 200.0:
        found += 1
        log("RUN react=" + str(react) + " speed=" + str(round(speed, 1)) + " gs=" + str(round(gs, 1)) + " should=" + str(sm) + " max=" + str(round(max_speed, 1)))
log("found=" + str(found) + " peds=" + str(len(peds)))
