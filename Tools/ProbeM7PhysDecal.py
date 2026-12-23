import unreal as u

names = [n for n in dir(u.PhysicalSurface) if "SURF" in n.upper() or "TYPE" in n.upper() or n.startswith("SURFACE")]
u.log("M7P phys " + ",".join(names[:40]))
u.log("M7P domain " + ",".join([n for n in dir(u.MaterialDomain) if n.startswith("MD_")]))
u.log("M7P blend " + ",".join([n for n in dir(u.BlendMode) if "DECAL" in n or "TRANS" in n or "MOD" in n]))
try:
    u.log("M7P decal blend " + str(u.DecalBlendMode.DBM_TRANSLUCENT))
except Exception as exc:
    u.log("M7P decal blend fail " + str(exc))

mat = u.EditorAssetLibrary.load_asset("/Game/Combat/FX/M_DecalBlood")
if mat:
    try:
        u.log("M7P blood domain=" + str(mat.get_editor_property("material_domain")) + " blend=" + str(mat.get_editor_property("blend_mode")))
    except Exception as exc:
        u.log("M7P blood props fail " + str(exc))
    try:
        stats = u.MaterialEditingLibrary.get_statistics(mat)
        u.log("M7P stats " + str(stats))
    except Exception as exc:
        u.log("M7P stats fail " + str(exc))

# compile log
try:
    u.MaterialEditingLibrary.recompile_material(mat)
    u.log("M7P recompile done")
except Exception as exc:
    u.log("M7P recompile fail " + str(exc))
