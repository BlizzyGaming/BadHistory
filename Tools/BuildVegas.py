"""One-time Unreal Editor Python construction script. Coordinates are in metres."""
import unreal as u
import random
from math import sin, cos, radians

root = '/Game/LasVegas'
path = root + '/Maps/L_LasVegas_Prototype'
assets = u.get_editor_subsystem(u.EditorAssetSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
V = u.Vector
if assets.does_asset_exist(path):
    raise RuntimeError('Preserving existing prototype. Use a new map name for a second build.')
world = u.EditorLoadingAndSavingUtils.new_blank_map(False)
cube = u.load_asset('/Engine/BasicShapes/Cube')
sphere = u.load_asset('/Engine/BasicShapes/Sphere')
assert cube and sphere
palette = dict(Sand='C69768', Mesa='A86247', Road='414249', Walk='CCBDA8',
               Cream='FFE5AE', Lemon='FFB527', Coral='CF4333', Turquoise='218886',
               Glass='193341', Clay='BA704B', Plum='772847', Metal='504844',
               Sage='68754A', White='FFF4D9')
mats = {}
for key, rgb in palette.items():
    folder = root + '/Materials'
    name = 'M_LV_' + key
    if assets.does_asset_exist(folder+'/'+name):
        mats[key] = assets.load_asset(folder+'/'+name)
        continue
    m = u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    ed = u.MaterialEditingLibrary
    node = ed.create_material_expression(m,u.MaterialExpressionConstant3Vector,-350,0)
    node.set_editor_property('constant',u.LinearColor(*[(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)],1))
    ed.connect_material_property(node,'',u.MaterialProperty.MP_BASE_COLOR)
    # Shader compilation runs when opened with rendering enabled.
    assert assets.save_loaded_asset(m,False)
    mats[key] = m

def spawn(cls,label,x,y,z,yaw=0):
    a = actors.spawn_actor_from_class(cls,V(x*100,y*100,z*100),u.Rotator(0,0,yaw))
    a.set_actor_label(label)
    a.set_folder_path(group)
    return a

def box(name,x,y,b,w,d,h,color,yaw=0,solid=True,mesh=cube):
    a = spawn(u.StaticMeshActor,name,x,y,b+h/2,yaw)
    c = a.static_mesh_component
    c.set_static_mesh(mesh)
    c.set_material(0,mats[color])
    a.set_actor_scale3d(V(w,d,h))
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    if not solid:
        c.set_cast_shadow(False)
    return a

def lettering(title,x,y,z,size,yaw):
    a = spawn(u.TextRenderActor,title,x,y,z,yaw)
    t = a.get_component_by_class(u.TextRenderComponent)
    t.set_text(title)
    t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    t.set_world_size(size*100)
    t.set_text_render_color(u.Color(255,233,154,255))

group='01 Streets'
box('Desert floor',0,0,-2,510,510,1.88,'Sand')
# Continuous north-south avenues. Cross streets stop at their edges.
for x,w in [(-124,16),(0,24),(124,16)]:
    box('Casino Strip' if not x else 'Avenue',x,0,-.12,w,400,.12,'Road')
    for i in range(-195,200,6):
        if min(abs(i-j) for j in (-124,0,124))<12: continue
        box('Center dash',x,i,0,.18,3,.012,'Lemon',solid=False)
        if not x:
            for s in (-6,6):
                box('Lane dash',s,i,0,.12,3,.012,'White',solid=False)
for y in (-124,0,124):
    for l,r in [(-200,-132),(-116,-12),(12,116),(132,215)]:
        box('Desert highway' if not y else 'Cross street',(l+r)/2,y,-.12,r-l,16,.12,'Road')
        for i in range(l+5,r-3,6):
            box('Center dash',i,y,0,3,.18,.012,'Lemon',solid=False)
for sx in (-1,1):
    for sy in (-1,1):
        box('Block paving',64*sx,62*sy,-.12,104,108,.24,'Walk')
        for x in (14,114):
            for y in (11,62,113):
                box('Lamp standard',sx*x,sy*y,.12,.18,.18,7,'Metal')
                box('Lamp arm',sx*(x+(-.85 if x==14 else .85)),sy*y,7.12,2,.35,.18,'Metal')
                box('Lamp lens',sx*(x+(-1.55 if x==14 else 1.55)),sy*y,6.96,.65,.36,.16,'Cream')
        for n in range(6):
            box('Zebra crossing',sx*(1+2*n),sy*10,0,.85,3,.014,'White',solid=False)
            if n<4:
                box('Zebra crossing',sx*14,sy*(1+2*n),0,3,.85,.014,'White',solid=False)
        box('Rear service lane',sx*68,sy*62,.12,9,108,.024,'Road')


def shop(title,x,y,w,d,h,paint,trim):
    # Facades face the nearest outside street.
    s = 1 if (x<0) == (abs(x)<68) else -1
    face = x+s*w/2
    yaw = 0 if s>0 else 180
    box(title,x,y,.12,w,d,h,paint)
    box('Roof coping',x,y,.12+h,w+.5,d+.5,.35,trim)
    box('Entry',face+s*.04,y,.12,.08,1.9,2.45,'Glass',solid=False)
    for side in (-1,1):
        box('Store glass',face+s*.04,y+side*d*.27,.73,.08,d*.37,1.7,'Glass',solid=False)
    box('Canopy',face+s*1.2,y,2.85,2.4,d,.35,trim)
    box('Marquee',face+s*.25,y,3.2,.5,d*.92,1.7,'Plum')
    lettering(title,face+s*.55,y,3.48,min(1.25,d/len(title)),yaw)
    for k in range(6,int(h)-1,3):
        box('Ribbon window',face+s*.05,y,k,.1,d*.95,1.65,'Glass',solid=False)
        box('Sun shade',face+s*.35,y,k+1.65,.7,d,.2,trim)

group='02 Strip/Pizza and retail'
shop('LUCKY SLICE PIZZA',-33,-30,26,23,5,'Cream','Coral')
shop('DUSTY RECORDS',-34,-91,28,30,5,'Turquoise','Lemon')
shop('SUNDIAL BOWLING',-92,-78,28,48,7,'Cream','Turquoise')
shop('CANYON DRUGS',-92,-27,26,24,5,'Clay','Cream')
group='02 Strip/Casinos'
shop('COPPER COMET CASINO',38,-48,38,60,10,'Clay','Lemon')
shop('VELVET DICE',91,-47,30,50,7,'Plum','Coral')
group='02 Strip/Hotel'
shop('MIRAGE BELL HOTEL',37,42,36,46,29,'Cream','Turquoise')
shop('STARLIGHT DINER',35,94,30,26,5,'Coral','Cream')
for x,y,s in [(17,-85,-1),(-17,-57,1),(17,76,-1)]:
    for off in (-1.5,1.5):
        box('Pylon',x,y+off,.12,.4,.4,12,'Metal')
    box('Blade',x,y,6,.65,5,8,'Plum')
    for i,word in enumerate(('PLAY','COMET') if y==-85 else (('STAY','BELL') if y>0 else ('HOT','PIZZA'))):
        lettering(word,x+s*.37,y,10.3-2*i,1.38,180 if s<0 else 0)
    for i in range(8):
        box('Chaser lamp',x+s*.36,y-2.1+i*.6,13.36,.16,.32,.32,'Lemon',mesh=sphere,solid=False)
    box('Diamond',x,y,14,.48,3,3,'Coral').set_actor_rotation(u.Rotator(45,0,0),False)

group='03 Motor court'
shop('JACKRABBIT GAS',-46,30,22,22,5,'Cream','Coral')
shop('ACE GARAGE',-40,88,34,38,6,'Clay','Turquoise')
for y in (78,98):
    box('Roll up bay',-22.89,y,.12,.21,6,2.7,'Metal')
box('Pump canopy',-24,30,5.2,14,26,.6,'Coral')
for y in (22,30,38):
    box('Canopy post',-24,y,.12,.35,.35,5.08,'Metal')
    for side in (-2,2):
        box('Pump',-24,y+side,.12,.8,1,1.7,'Coral')
        box('Meter',-24,y+side,1.82,.82,1.02,.5,'Cream')
group='04 Parking'
for x,y,w,d in [(-37,-59,38,24),(41,-95,38,28),(94,-94,36,32),(94,61,36,86),(-94,29,36,30)]:
    box('Parking apron',x,y,.12,w,d,.025,'Road')
    for i in range(-5,6):
        for j in (-1,1):
            box('Stall stripe',x+i*3,y+j*(d/2-3),.145,.1,5.6,.012,'White',solid=False)
group='05 Residential'
for x in (-101,-83):
    for y in (56,78,100):
        s = 1 if x==-83 else -1
        box('Bungalow',x,y,.12,12,14,3.3,'Cream' if y!=78 else 'Turquoise')
        box('Flat roof',x,y,3.42,13,15,.36,'Clay')
        box('Front door',x+s*6.05,y,.12,.1,1.15,2.2,'Coral',solid=False)
        box('Picture window',x+s*6.05,y+3,1,.1,3.6,1.45,'Glass',solid=False)
        box('Porch',x+s*7,y,2.7,2,5,.18,'Clay')
        box('Garden wall',x,y-8,.12,14,.28,1,'Clay')


group='06 Mojave'
rng = random.Random(1976)
for i in range(40):
    angle = radians(i*9+4)
    x,y = 232*cos(angle),232*sin(angle)
    if abs(y)<16 or abs(x)<16 or abs(abs(y)-124)<30 or abs(abs(x)-124)<30:
        continue
    h = rng.uniform(20,54)
    box('Red sandstone',x,y,-h*.48,65,50,h,'Mesa',i*9,mesh=sphere)
    box('Butte',x,y,-1,23,32,h*.62,'Clay',i*9)
for i in range(85):
    x,y = rng.uniform(-205,205),rng.uniform(-205,205)
    if max(abs(x),abs(y))<138 or min(abs(abs(p)-124) for p in (x,y))<12 or min(abs(x),abs(y))<16:
        continue
    box('Creosote',x,y,-.47,1.7,1.3,1.1,'Sage',mesh=sphere)
    box('Rock',x+1.35,y,-.46,1.2,1,.88,'Clay',mesh=sphere)
group='07 Skyline'
for x in (-16,16):
    for y in (-107,-70,-15,15,62,106):
        box('Palm trunk',x,y,.12,.45,.45,8,'Clay')
        for a in range(0,360,60):
            box('Palm frond',x+1.35*cos(radians(a)),y+1.35*sin(radians(a)),7.88,3.3,.95,.58,'Sage',a,mesh=sphere,solid=False)

group='08 Player'
start = spawn(u.PlayerStart,'Pizza sidewalk',-16,-30,1.17,0)
group='09 Daylight'
sun = spawn(u.DirectionalLight,'Late afternoon',0,0,50)
sun.set_actor_rotation(u.Rotator(0,-32,145),False)
light = sun.get_component_by_class(u.DirectionalLightComponent)
light.set_mobility(u.ComponentMobility.MOVABLE)
light.set_intensity(7.5)
light.set_light_color(u.LinearColor(1,.78,.56,1))
light.set_editor_property('atmosphere_sun_light',True)
spawn(u.SkyAtmosphere,'High desert sky',0,0,0)
sky = spawn(u.SkyLight,'Sky fill',0,0,20).get_component_by_class(u.SkyLightComponent)
sky.set_mobility(u.ComponentMobility.MOVABLE)
sky.set_editor_property('real_time_capture',True)
spawn(u.ExponentialHeightFog,'Desert haze',0,0,-4)


group='10 Navigation'
vol = spawn(u.NavMeshBoundsVolume,'Pedestrian district',0,0,1)
vol.set_actor_scale3d(V(201,201,5))
u.log('LV volume '+str(vol.get_actor_bounds(False)))
actors.set_selected_level_actors([])
u.SystemLibrary.execute_console_command(world,'RebuildNavigation')
u.log('LV actors '+str(len(actors.get_all_level_actors())))
assert u.EditorLoadingAndSavingUtils.save_map(world,path)
u.log('LV SAVED')




