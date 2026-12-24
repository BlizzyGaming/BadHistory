"""Only run in the new level's PIE world. No actor changes outside Play."""
import unreal as u
from pathlib import Path
out=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/"Strip76"
e=u.get_editor_subsystem(u.UnrealEditorSubsystem)
w=e.get_game_world()
assert w and "L_Strip_1976" in w.get_path_name()
gs=u.GameplayStatics
pc=gs.get_player_controller(w,0)
p=gs.get_player_character(w,0)
def log(*args):
    u.log("S76 PLAY "+" ".join(map(str,args)))
def actors(path):
    name=path.split("/")[-1]
    return list(gs.get_all_actors_of_class(w,u.load_class(None,"/Game/"+path+"."+name+"_C")))
def key(name,down):
    u.SystemLibrary.execute_console_command(w,"Input."+("+" if down else "-")+"key "+name+" true",None)
def release():
    for k in ("W","Two","F","LeftMouseButton","H","One","S"):
        key(k,False)
def capture(name):
    u.AutomationLibrary.take_high_res_screenshot(1440,810,str(out/(name+".png")))
def test():
    release()
    yield 2
    log("world",w.get_path_name(),"mode",gs.get_game_mode(w).get_class().get_name(),"player",p.get_actor_location())
    cars=actors("Vehicles/BP_Silverline")
    walkers=actors("Pedestrians/BP_Pedestrian")
    traffic=actors("Traffic/BP_TrafficCar")
    hostile=actors("Combat/BP_HostileNPC")
    log("counts",len(cars),"Silverlines",len(walkers),"walkers",len(traffic),"traffic",len(hostile),"hostiles")
    log("traffic moving",sum(a.get_velocity().length()>40 for a in traffic),"walkers moving",sum(a.get_velocity().length()>10 for a in walkers))
    for dst in [(1600,-3000,111),(-1600,8800,111),(1650,2100,111),(15500,0,110)]:
        path=u.NavigationSystemV1.find_path_to_location_synchronously(w,p.get_actor_location(),u.Vector(*dst))
        log("route",dst,bool(path and path.is_valid() and not path.is_partial()))
    capture("Spawn")
    yield 1
    key("Two",True)
    yield .4
    key("Two",False)
    yield 1.4
    log("armed",p.weapon_slot,p.loaded_ammo,"still",p.get_velocity().length())
    key("LeftMouseButton",True)
    yield .45
    key("LeftMouseButton",False)
    yield .5
    log("fired",p.loaded_ammo,"still",p.get_velocity().length())
    key("One",True)
    yield .4
    key("One",False)
    car=min(cars,key=lambda a:(a.get_actor_location()-p.get_actor_location()).length())
    pos=car.get_actor_location()
    log("car",car.get_name(),pos)
    p.set_actor_location(pos-car.get_actor_right_vector()*145+u.Vector(0,0,97),False,True)
    yield .7
    key("F",True)
    yield .5
    key("F",False)
    yield .8
    log("enter",pc.get_controlled_pawn().get_class().get_name())
    if pc.get_controlled_pawn()==car:
        start=car.get_actor_location()
        key("W",True)
        for _ in range(20):
            yield .35
            if (car.get_actor_location()-start).length()>750:
                break
        key("W",False)
        log("drive",round((car.get_actor_location()-start).length(),1),"cm","velocity",car.get_velocity())
        capture("Drive")
        key("S",True)
        for _ in range(12):
            yield .2
            if car.get_velocity().length()<85 or car.get_velocity().y>0:
                break
        key("S",False)
        yield 1.3
        key("F",True)
        yield .5
        key("F",False)
        yield .7
        log("exit",pc.get_controlled_pawn().get_class().get_name())
    log("done")
steps=test()
due=0
def tick(dt):
    global due
    try:
        if not u.SystemLibrary.is_valid(w):raise StopIteration
        t=gs.get_time_seconds(w)
        if t>=due:due=t+next(steps)
    except BaseException as err:
        u.unregister_slate_post_tick_callback(handle)
        if u.SystemLibrary.is_valid(w): release()
        if not isinstance(err,StopIteration):raise
handle=u.register_slate_post_tick_callback(tick)
