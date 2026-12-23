import unreal as u

a = u.EditorAssetLibrary
settings = u.get_default_object(u.PhysicsSettings)
u.log("M7S2 props " + ",".join([p for p in dir(settings) if "surf" in p.lower() or "phys" in p.lower()]))
try:
    u.log("M7S2 has PhysicalSurfaceName=" + str(hasattr(u, "PhysicalSurfaceName")))
    if hasattr(u, "PhysicalSurfaceName"):
        u.log("M7S2 PSN " + ",".join([n for n in dir(u.PhysicalSurfaceName) if not n.startswith("_")]))
except Exception as exc:
    u.log("M7S2 PSN fail " + str(exc))

names = [
    (1, "Concrete"),
    (2, "Asphalt"),
    (3, "Wood"),
    (4, "Metal"),
    (5, "Glass"),
    (6, "Dirt"),
    (7, "Flesh"),
]
entries = []
for idx, name in names:
    try:
        item = u.PhysicalSurfaceName()
        # try common field names
        for key, value in [("type", idx), ("name", name), ("Type", idx), ("Name", name)]:
            try:
                item.set_editor_property(key, value)
            except Exception:
                pass
        entries.append(item)
        u.log("M7S2 item " + name + " " + str(item))
    except Exception as exc:
        u.log("M7S2 item fail " + name + " " + str(exc))

try:
    settings.set_editor_property("physical_surfaces", entries)
    u.log("M7S2 set surfaces=" + str(settings.get_editor_property("physical_surfaces")))
except Exception as exc:
    u.log("M7S2 set surfaces fail " + str(exc))

try:
    settings.save_config()
    u.log("M7S2 save_config ok")
except Exception as exc:
    u.log("M7S2 save_config fail " + str(exc))

u.log("M7S2 enum after=" + ",".join([n for n in dir(u.PhysicalSurface) if n.startswith("SURFACE")]))
pm = a.load_asset("/Game/Combat/Physics/PM_Asphalt")
try:
    pm.set_editor_property("surface_type", u.PhysicalSurface.SURFACE_TYPE2)
    u.log("M7S2 asphalt=" + str(pm.get_editor_property("surface_type")))
except Exception as exc:
    u.log("M7S2 asphalt fail " + str(exc))
