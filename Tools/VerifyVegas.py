"""Read back the saved map in Unreal and check key gameplay assumptions."""
import unreal as u
V = u.Vector
world = u.EditorLoadingAndSavingUtils.load_map('/Game/LasVegas/Maps/L_LasVegas_Prototype')
assert world
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
def of(cls):
    return [a for a in actors if isinstance(a,cls)]
starts = of(u.PlayerStart)
assert len(starts)==1
pos = starts[0].get_actor_location()
u.log('LV start '+str(pos))
assert abs(pos.x+1600)<1 and abs(pos.y+3000)<1
vol = of(u.NavMeshBoundsVolume)[0]
u.log('LV nav bounds '+str(vol.get_actor_bounds(False))+' recast '+str(len(of(u.RecastNavMesh))))
assert vol.get_actor_bounds(False)[1].x>=20000
meshes = of(u.StaticMeshActor)
assert len(meshes)>500
solid = []
for a in meshes:
    c = a.static_mesh_component
    assert c.static_mesh and c.get_material(0), a.get_actor_label()
    if str(c.get_collision_profile_name())=='BlockAll':
        solid.append(a)
        origin,half = a.get_actor_bounds(False)
        assert (abs(origin.x-pos.x)>half.x+43 or abs(origin.y-pos.y)>half.y+43 or
                abs(origin.z-pos.z)>half.z+96), a.get_actor_label()
u.log('LV meshes '+str(len(meshes))+' solid '+str(len(solid)))
for label in ['Casino Strip','Avenue','Cross street','Block paving','LUCKY SLICE PIZZA','COPPER COMET CASINO','Bungalow','Desert highway']:
    assert any(a.get_actor_label()==label for a in solid),label
for name in ['ThirdPersonCharacter','ThirdPersonPlayerController','ThirdPersonGameMode']:
    bp=u.load_asset('/Game/ThirdPerson/Blueprints/BP_'+name)
    assert bp
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    u.log('LV compiled '+name)
u.log('LV PASS')
V=u.Vector
nav=u.NavigationSystemV1
for x,y in [(16,-30),(16,42),(-15,30),(-74,78),(175,0)]:
    p=nav.find_path_to_location_synchronously(world,V(-1600,-3000,15),V(x*100,y*100,15))
    u.log('LV route '+str((x,y,p,p and p.is_valid(),p and p.is_partial())))
    assert p and p.is_valid() and not p.is_partial()
