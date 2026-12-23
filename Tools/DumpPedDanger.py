"""Dump pedestrian distances and combat reaction state."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7D no game world")
else:
    char = u.GameplayStatics.get_player_character(world, 0)
    directors = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatDirector.BP_CombatDirector_C"))
    d = directors[0] if directors else None
    now = u.GameplayStatics.get_time_seconds(world)
    if d:
        u.log("M7D now=" + str(now) + " danger until=" + str(d.danger_until) + " kind=" + str(d.danger_kind) + " point=" + str(d.danger_point) + " radius=" + str(d.danger_radius))
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    near = 0
    for p in peds:
        dist = (p.get_actor_location() - char.get_actor_location()).length()
        if dist < 1800:
            near += 1
            u.log("M7D ped dist=" + str(round(dist, 1)) + " code=" + str(p.reaction_code) + " panic=" + str(p.panic_delay) + " hold=" + str(p.combat_hold) + " talk=" + str(p.talking) + " speed=" + str(round(p.get_velocity().length(), 1)))
    u.log("M7D near=" + str(near) + " total=" + str(len(peds)))
    u.log("M7D done")
