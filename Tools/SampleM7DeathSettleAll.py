"""Sample every defeated civilian for ragdoll settle."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
count = 0
for p in u.GameplayStatics.get_all_actors_of_class(world, ped_cls):
    if p.dead:
        count += 1
        mesh = p.mesh
        pelvis = mesh.get_socket_location("pelvis") if mesh else p.get_actor_location()
        vel = mesh.get_physics_linear_velocity("pelvis") if mesh else u.Vector(0, 0, 0)
        u.log("M7DS " + p.get_name() + " ragdoll=" + str(p.ragdoll) + " pelvis=" + str(pelvis) + " speed=" + str(vel.length()) + " wounds=" + str(p.wound_count) + " loc=" + str(p.get_actor_location()))
u.log("M7DS dead=" + str(count))
