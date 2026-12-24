"""Construct the separate UE level. Never replace an existing map or switch with dirty maps."""
import json,hashlib
from pathlib import Path
import unreal as u

path="/Game/LasVegas/Maps/L_Strip_1976"
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
cache=root/"Saved/Strip76"
data=json.loads((cache/"district.json").read_text())
assets=u.EditorAssetLibrary
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
save=u.EditorLoadingAndSavingUtils
V,R=u.Vector,u.Rotator
def log(*message):
    u.log("S76 "+" ".join(map(str,message)))

def spawn(cls,name,group,x,y,z,yaw=0):
    a=actors.spawn_actor_from_class(cls,V(100*x,100*y,100*z),R(0,0,yaw))
    assert a,name
    a.set_actor_label(name)
    a.set_folder_path("Strip 1976/"+group)
    return a

def col(rgb):
    return u.LinearColor(*[(n/255)**2.2 for n in bytes.fromhex(rgb)],1)

def light_rig():
    def light(cls,name,xyz,kind):
        c=spawn(cls,name,"Lighting",*xyz).get_component_by_class(kind)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        return c
    sun=light(u.DirectionalLight,"Setting sun",(-40,0,85),u.DirectionalLightComponent)
    sun.get_owner().set_actor_rotation(R(0,-12,39),False)
    sun.set_intensity(5.4)
    sun.set_light_color(col("FFE5CE"))
    sun.set_editor_property("atmosphere_sun_light",True)
    sun.set_editor_property("light_source_angle",1.07)
    spawn(u.SkyAtmosphere,"Mojave sky","Lighting",0,0,0)
    sky=light(u.SkyLight,"Valley bounce",(0,0,25),u.SkyLightComponent)
    sky.set_editor_property("real_time_capture",True)
    sky.set_intensity(1.6)
    fog=spawn(u.ExponentialHeightFog,"Dust and distance","Lighting",0,0,-2)
    haze=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    haze.set_fog_density(.015)
    haze.set_fog_height_falloff(.055)
    haze.set_start_distance(4200)
    for i,(x,y,z,c,lm,r) in enumerate(data["lights"]):
        comp=light(u.PointLight,"Marquee bounce %02d"%i,(x,y,z),u.PointLightComponent)
        comp.set_cast_shadows(False)
        comp.set_editor_property("intensity_units",u.LightUnits.LUMENS)
        comp.set_intensity(lm*(.28 if z>9 else .105))
        comp.set_light_color(col(c))
        comp.set_attenuation_radius(r*100)
        comp.set_source_radius(62)
        comp.set_editor_property("max_draw_distance",11200)
        comp.set_editor_property("max_distance_fade_range",2900)
    log("lighting complete")

def build():
    assert not level.is_in_play_in_editor()
    assert not save.get_dirty_map_packages(),"Save your open level first"
    assert not assets.does_asset_exist(path),"Existing Strip map preserved"
    m={key:assets.load_asset("/Game/LasVegas/Strip76/Meshes/SM_"+key) for key in data["assets"]}
    assert all(m.values()),[k for k,v in m.items() if not v]
    mode=assets.load_blueprint_class("/Game/Pedestrians/BP_CityMode")
    assert mode
    world=save.new_blank_map(False)
    settings=world.get_world_settings()
    settings.set_editor_property("default_game_mode",mode)
    assert settings.get_editor_property("default_game_mode")==mode
    log("world ready",mode)
    spawn(u.PlayerStart,"Supper club sidewalk","Play",-15.95,-30,1.17,12)
    light_rig()
    populate(data,m)
    vol=spawn(u.NavMeshBoundsVolume,"Public street network","Navigation",0,0,1)
    vol.set_actor_scale3d(V(207,207,6))
    log("navigation bounds",vol.get_actor_bounds(False))
    actors.set_selected_level_actors([])
    editor.set_level_viewport_camera_info(V(-829,-6132,346),R(0,11,47))
    assert save.save_map(world,path)
    log("SAVED",path,len(data["instances"]),len(m))
    log("prototype checksum",hashlib.sha256((root/"Content/LasVegas/Maps/L_LasVegas_Prototype.umap").read_bytes()).hexdigest())
    # Reload so Recast allocates its tile pool against the final scaled brush.
    # Run Nav.py after asynchronous generation to validate and persist the tiles.
    world=save.load_map(path)
    vol=next(a for a in actors.get_all_level_actors() if isinstance(a,u.NavMeshBoundsVolume))
    u.NavigationSystemV1.get_navigation_system(world).on_navigation_bounds_updated(vol)

def populate(data,m):
    for idx,(name,x,y,z,yaw,scale) in enumerate(data["instances"]):
        item=data["assets"][name]
        a=spawn(u.StaticMeshActor,name+" %03d"%idx,item["folder"],x,y,z,yaw)
        comp=a.static_mesh_component
        comp.set_static_mesh(m[name])
        a.set_actor_scale3d(V(*scale) if isinstance(scale,list) else V(scale,scale,scale))
        solid=item["collision"]=="solid"
        comp.set_collision_profile_name("BlockAll" if solid else "NoCollision")
        if item["cull"]:
            comp.set_editor_property("ld_max_draw_distance",item["cull"]*100.)
        if name in ("WalkJoints","TrafficPaint","Spines","Brush","Hydrant","Scrub"):
            comp.set_cast_shadow(False)
        if idx%150==0:log("placing",idx,name)

if __name__=="__main__":
    build()
