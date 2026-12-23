"""Reload the prototype map without saving, to discard the temporary bounds probe spawn."""
import unreal as u

dirty = u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
u.log("RELOAD dirty_before=" + str(dirty))
world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
u.log("RELOAD loaded=" + str(bool(world)))
u.log("RELOAD dirty_after=" + str(u.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
