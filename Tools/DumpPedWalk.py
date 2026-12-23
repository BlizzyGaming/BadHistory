"""Sample pedestrian locomotion speeds and animation state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7PW no game world")
else:
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    walking = 0
    idle = 0
    sliding = 0
    for p in peds:
        speed = p.get_velocity().length()
        mesh = p.mesh
        anim = mesh.get_anim_instance() if mesh else None
        should = None
        if anim:
            try:
                should = anim.get_editor_property("should_move")
            except Exception:
                should = None
        if speed > 40:
            walking += 1
            if should is False:
                sliding += 1
        else:
            idle += 1
        if walking + idle <= 6:
            u.log("M7PW speed=" + str(round(speed, 1)) + " should=" + str(should) + " code=" + str(p.reaction_code) + " dead=" + str(p.dead))
    u.log("M7PW walking=" + str(walking) + " idle=" + str(idle) + " sliding=" + str(sliding) + " total=" + str(len(peds)))
    u.log("M7PW done")
