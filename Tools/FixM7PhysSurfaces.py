import unreal as u

a = u.EditorAssetLibrary
pm = a.load_asset("/Game/Combat/Physics/PM_Concrete")
u.log("M7S pm=" + str(pm) + " current=" + str(pm.get_editor_property("surface_type") if pm else None))
u.log("M7S enum dir=" + ",".join([n for n in dir(u.PhysicalSurface) if not n.startswith("_")]))

candidates = []
for name in ["SURFACE_TYPE1", "SURFACE_TYPE_1", "SURFACETYPE1"]:
    if hasattr(u.PhysicalSurface, name):
        candidates.append(name)

for value in [
    1,
    getattr(u.PhysicalSurface, "SURFACE_TYPE_DEFAULT"),
]:
    try:
        pm.set_editor_property("surface_type", value)
        u.log("M7S set ok " + str(value) + " now=" + str(pm.get_editor_property("surface_type")))
    except Exception as exc:
        u.log("M7S set fail " + str(value) + " " + str(exc))

try:
    casted = u.PhysicalSurface.cast(1)
    u.log("M7S cast1=" + str(casted))
    pm.set_editor_property("surface_type", casted)
    u.log("M7S cast set now=" + str(pm.get_editor_property("surface_type")))
except Exception as exc:
    u.log("M7S cast fail " + str(exc))

# Reload physics settings if possible
try:
    settings = u.get_default_object(u.PhysicsSettings)
    surfaces = settings.get_editor_property("physical_surfaces")
    u.log("M7S settings surfaces=" + str(surfaces))
except Exception as exc:
    u.log("M7S settings fail " + str(exc))
