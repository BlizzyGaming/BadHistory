import unreal as u
path='/Game/LasVegas/Maps/L_LasVegas_Prototype'
world=u.EditorLoadingAndSavingUtils.load_map(path)
assert world
V=u.Vector
nav=u.NavigationSystemV1
u.SystemLibrary.execute_console_command(world,'RebuildNavigation')
for x,y in [(16,-30),(16,42),(-15,30),(-74,78),(175,0)]:
    p=nav.find_path_to_location_synchronously(world,V(-1600,-3000,15),V(x*100,y*100,15))
    u.log('LV route '+str((x,y,p,p and p.is_valid(),p and p.is_partial())))
    assert p and p.is_valid() and not p.is_partial()
assert u.EditorLoadingAndSavingUtils.save_map(world,path)
