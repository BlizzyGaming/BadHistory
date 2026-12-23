"""Sample defeated civilian ragdoll settle and nearby health."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7DED no world")
else:
    ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
    for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
        if p.dead or p.get_name() in ("BP_Pedestrian_C_0", "BP_Pedestrian_C_1"):
            mesh = p.mesh
            pelvis = mesh.get_socket_location("pelvis") if mesh else None
            u.log(
                "M7DED " + p.get_name()
                + " hp=" + str(p.health)
                + " dead=" + str(p.dead)
                + " ragdoll=" + str(p.ragdoll)
                + " wounds=" + str(p.wound_count)
                + " actor=" + str(p.get_actor_location())
                + " pelvis=" + str(pelvis)
                + " speed=" + str(p.get_velocity().length())
            )
