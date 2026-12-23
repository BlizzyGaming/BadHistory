"""Remove accidental probe actors, rebuild the temp traffic map, and restore the prototype."""
import unreal as u

a = u.EditorAssetLibrary
actors = u.get_editor_subsystem(u.EditorActorSubsystem)


def log(msg):
    u.log("TFIX " + str(msg))


# Delete the previous temp map so it can be rewritten.
if a.does_asset_exist("/Game/Developers/TrafficQA/Play"):
    log("delete Play " + str(a.delete_asset("/Game/Developers/TrafficQA/Play")))

world = u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
removed = 0
for actor in list(actors.get_all_level_actors()):
    name = actor.get_class().get_name()
    if "TEMP_Traffic" in name or "TEMP_Play" in name:
        actors.destroy_actor(actor)
        removed += 1
log("removed_from_prototype " + str(removed))
# Do not save the prototype unless a probe was actually removed.
if removed:
    assert u.EditorLoadingAndSavingUtils.save_map(world, "/Game/LasVegas/Maps/L_LasVegas_Prototype")
    log("saved prototype after probe removal")
else:
    log("prototype unchanged")

probe = a.load_blueprint_class("/Game/Developers/TrafficQA/TEMP_Traffic")
actors.spawn_actor_from_class(probe, u.Vector())
assert u.EditorLoadingAndSavingUtils.save_map(world, "/Game/Developers/TrafficQA/Play")
log("saved temp map")

# Reload prototype so the editor is not left on the temp map.
u.EditorLoadingAndSavingUtils.load_map("/Game/LasVegas/Maps/L_LasVegas_Prototype")
left = 0
for actor in actors.get_all_level_actors():
    if "TEMP_Traffic" in actor.get_class().get_name():
        left += 1
log("prototype_probe_left " + str(left))
