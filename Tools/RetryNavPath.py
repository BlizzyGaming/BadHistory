"""Retry the east-sidewalk navigation query with nearby sample points."""
import unreal as u

world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
V = u.Vector
samples = [
    ((1600, -3600, 13), (1600, -1500, 13)),
    ((1600, -3600, 111), (1600, -1500, 111)),
    ((1650, -3600, 111), (1650, -1800, 111)),
    ((1600, -3500, 111), (1600, -1600, 111)),
    ((16 * 100, -36 * 100, 13), (16 * 100, -15 * 100, 13)),
]
for i, (start, end) in enumerate(samples):
    path = u.NavigationSystemV1.find_path_to_location_synchronously(world, V(*start), V(*end))
    ok = bool(path and path.is_valid() and not path.is_partial())
    pts = 0
    if path:
        try:
            pts = len(path.path_points)
        except Exception:
            pts = -1
    u.log("NAVRETRY " + str(i) + " ok=" + str(ok) + " pts=" + str(pts) + " " + str(start) + " -> " + str(end))
