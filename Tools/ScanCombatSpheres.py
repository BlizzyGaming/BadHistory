"""List visible unmaterialed sphere meshes during combat PIE."""
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if not world:
    u.log("M7SPH no game world")
else:
    visible = 0
    gray = 0
    samples = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        actor_hidden = False
        try:
            actor_hidden = bool(actor.get_editor_property("hidden"))
        except Exception:
            actor_hidden = False
        for comp in actor.get_components_by_class(u.StaticMeshComponent):
            mesh = comp.get_editor_property("static_mesh")
            if not mesh or "Sphere" not in mesh.get_name():
                continue
            if actor_hidden or not comp.is_visible():
                continue
            visible += 1
            mat = None
            try:
                mat = comp.get_material(0)
            except Exception:
                mat = None
            mat_name = mat.get_name() if mat else "None"
            if mat is None or "DefaultMaterial" in mat_name or "WorldGridMaterial" in mat_name:
                gray += 1
                if len(samples) < 10:
                    samples.append(actor.get_class().get_name() + " " + actor.get_name() + " mat=" + mat_name)
    u.log("M7SPH visible_spheres=" + str(visible) + " gray=" + str(gray))
    for sample in samples:
        u.log("M7SPH gray " + sample)
    fx = u.GameplayStatics.get_all_actors_of_class(world, u.load_class(None, "/Game/Combat/BP_CombatFX.BP_CombatFX_C"))
    u.log("M7SPH fx=" + str(len(fx)))
    u.log("M7SPH done")
