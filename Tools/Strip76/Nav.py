"""Call after the new Strip map has reloaded and Recast has finished generating."""
import unreal as u
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
w=editor.get_editor_world()
assert "L_Strip_1976" in w.get_path_name()
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
nav=u.NavigationSystemV1
recast=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.RecastNavMesh))
u.log("S76 nav state "+str((nav.is_navigation_being_built(w),recast.get_actor_bounds(False))))
if nav.is_navigation_being_built(w):
    u.log("S76 generating")
else:
    targets=[(1600,-3000,110),(-1600,8800,111),(1600,2100,111),(15500,0,110),(-7300,5800,110)]
    paths=[nav.find_path_to_location_synchronously(w,u.Vector(-1595,-3000,112),u.Vector(*pos)) for pos in targets]
    valid=[bool(p and p.is_valid() and not p.is_partial()) for p in paths]
    u.log("S76 streets "+str(list(zip(targets,valid))))
    if all(valid):
        recast.modify()
        assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
        u.log("S76 navigation saved")
