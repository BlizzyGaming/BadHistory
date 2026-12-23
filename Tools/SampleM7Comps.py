import unreal as u
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
pawn = u.GameplayStatics.get_player_pawn(world, 0)
u.log("M7CP pawn=" + pawn.get_name())
for name in ("gun_mesh", "gun_body", "gun_barrel", "mesh"):
    try:
        val = pawn.get_editor_property(name)
        u.log("M7CP " + name + "=" + str(val))
    except Exception as exc:
        u.log("M7CP " + name + " fail " + repr(exc))
comps = pawn.get_components_by_class(u.StaticMeshComponent)
u.log("M7CP static count=" + str(len(comps)))
for c in comps:
    mesh = None
    try:
        mesh = c.get_editor_property("static_mesh")
    except Exception:
        pass
    u.log("M7CP comp " + c.get_name() + " mesh=" + str(mesh.get_name() if mesh else None) + " vis=" + str(c.is_visible()) + " loc=" + str(c.get_world_location()))
