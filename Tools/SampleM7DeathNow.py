"""Sample death pose, ragdoll, and nearby blood after a kill."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7DN no world")
else:
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
        if p.dead or p.health < 60.0:
            mesh = p.mesh
            pelvis = mesh.get_socket_location("pelvis")
            vel = mesh.get_physics_linear_velocity("pelvis") if hasattr(mesh, "get_physics_linear_velocity") else None
            u.log("M7DN " + p.get_name() + " hp=" + str(p.health) + " dead=" + str(p.dead) + " ragdoll=" + str(p.ragdoll) + " wounds=" + str(p.wound_count) + " pelvis=" + str(pelvis) + " actorz=" + str(p.get_actor_location().z) + " vel=" + str(vel))
    fx_cls = u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C")
    shot_cls = u.load_class(None, "/Game/Combat/BP_CombatShot.BP_CombatShot_C")
    u.log("M7DN fx=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(world, fx_cls)))) + " shots=" + str(len(list(u.GameplayStatics.get_all_actors_of_class(world, shot_cls)))))
