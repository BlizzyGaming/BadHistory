"""Sample dead NPC mesh physics, pelvis height, and whether they resume movement."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7DEAD no game world")
else:
    peds = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C"))
    hostiles = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C"))
    for label, actors in (("ped", peds), ("hostile", hostiles)):
        for actor in actors:
            if not actor.dead:
                continue
            mesh = actor.get_editor_property("mesh")
            pelvis = mesh.get_socket_location("pelvis")
            vel = mesh.get_physics_linear_velocity()
            u.log(
                "M7DEAD " + label
                + " ragdoll=" + str(actor.get_editor_property("ragdoll"))
                + " sim=" + str(mesh.is_simulating_physics())
                + " actor=" + str(actor.get_actor_location())
                + " mesh=" + str(mesh.get_world_location())
                + " pelvis=" + str(pelvis)
                + " meshvel=" + str(round(vel.length(), 1))
                + " actorspeed=" + str(round(actor.get_velocity().length(), 1))
                + " mode=" + str(actor.get_editor_property("character_movement").get_editor_property("movement_mode"))
            )
    routes = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Pedestrians/BP_WalkRoute.BP_WalkRoute_C"))
    held_dead = 0
    for route in routes:
        resident = route.get_editor_property("resident")
        if resident and resident.dead:
            held_dead += 1
    u.log("M7DEAD routes=" + str(len(routes)) + " holding_dead=" + str(held_dead) + " peds=" + str(len(peds)))
    u.log("M7DEAD done")
