"""Sample defeated civilians and hostiles for fall animation and ragdoll."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ped_cls = u.load_class(None, "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian_C")
host_cls = u.load_class(None, "/Game/Combat/BP_HostileNPC.BP_HostileNPC_C")
for label, cls in (("ped", ped_cls), ("host", host_cls)):
    dead = [p for p in u.GameplayStatics.get_all_actors_of_class(world, cls) if p.get_editor_property("dead")]
    u.log("M7RDTH " + label + " dead=" + str(len(dead)))
    for p in dead[:3]:
        mesh = p.get_editor_property("mesh")
        pelvis = mesh.get_socket_location("pelvis")
        ragdoll = None
        try:
            ragdoll = p.get_editor_property("ragdoll")
        except Exception:
            try:
                ragdoll = p.get_editor_property("bRagdoll")
            except Exception as exc:
                ragdoll = "fail " + repr(exc)[:60]
        u.log("M7RDTH " + p.get_name() + " hp=" + str(p.get_editor_property("health")) + " ragdoll=" + str(ragdoll) + " pelvisZ=" + str(round(pelvis.z, 1)) + " speed=" + str(round(p.get_velocity().length(), 1)))
u.AutomationLibrary.take_high_res_screenshot(1920, 1080, r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\M7R4_Death.png")
u.log("M7RDTH done")
