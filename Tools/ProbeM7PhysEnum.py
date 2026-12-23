import unreal as u
u.log("M7E " + ",".join(dir(u.PhysicalSurface)))
try:
    u.log("M7E SurfaceType " + ",".join(dir(u.EPhysicalSurface)))
except Exception as exc:
    u.log("M7E EPhysicalSurface fail " + str(exc))
