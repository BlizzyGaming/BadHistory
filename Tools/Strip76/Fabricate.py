"""Blender batch modeler. Coordinates throughout the district are Unreal metres."""
from pathlib import Path
from math import sin,cos,radians,pi
import sys,json
import bpy
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
cache=here.parents[1]/"MyProject/Saved/Strip76"
cache.mkdir(parents=True,exist_ok=True)
instances=[]
assets={}
lights=[]
def place(name,x=0,y=0,z=0,yaw=0,scale=1):
    instances.append((name,x,y,z,yaw,scale))

class Part:
    def __init__(self):
        self.vertices=[]
        self.faces=[]
        self.tex=[]
        self.slots={}
        self.ids=[]
    def face(self,points,m,uv=None):
        if uv is None:
            a,b,c=map(Vector,points[:3])
            n=(b-a).cross(c-a)
            i=max(range(3),key=lambda k:abs(n[k]))
            j,k=[coord for coord in range(3) if coord!=i]
            size=dict(Road=6.8,Lot=5.7,Walk=3,Stone=3.2,Sand=7,Rock=75,Marble=2,
                      Bark=1.4,Leaf=.8,LeafDark=.9,LeafLight=.9,Metal=3).get(m,4)
            uv=[(v[j]/size,v[k]/size) for v in points]
        index=len(self.vertices)
        self.vertices.extend((x,-y,z) for x,y,z in points)
        self.faces.append(tuple(reversed(range(index,len(self.vertices)))))
        self.tex.extend(reversed(uv))
        self.ids.append(self.slots.setdefault(m,len(self.slots)))
    def quad(self,a,b,c,d,mat):
        self.face((a,b,c,d),mat)
    def tri(self,a,b,c,mat):
        self.face((a,b,c),mat)
    def box(self,x,y,z,w,d,h,mat,yaw=0):
        s,c=sin(radians(yaw)),cos(radians(yaw))
        pts=[(x+c*u-s*v,y+s*u+c*v,z+t) for t in (-h*.5,h*.5)
             for u,v in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        for idx in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            self.face([pts[i] for i in idx],mat)
    def bar(self,a,b,r,m,n=8,r2=None):
        a,b=Vector(a),Vector(b)
        v=(b-a).normalized()
        e=v.cross(Vector((0,0,1)) if abs(v.z)<.9 else Vector((0,1,0))).normalized()
        f=v.cross(e)
        ring=[cos(2*pi*i/n)*e+sin(2*pi*i/n)*f for i in range(n)]
        lo=[tuple(a+r*d) for d in ring]
        hi=[tuple(b+(r2 if r2 is not None else r)*d) for d in ring]
        for i in range(n):
            self.quad(lo[i-1],lo[i],hi[i],hi[i-1],m)
            if i>=2:
                self.tri(lo[0],lo[i],lo[i-1],m)
                self.tri(hi[0],hi[i-1],hi[i],m)
    def poster(self,x,y,z,w,h,yaw,index):
        # UV origin in Blender is at the bottom. Tangent points to viewer's right.
        s,c=sin(radians(yaw)),cos(radians(yaw))
        corners=[(x+t*s*w/2,y-t*c*w/2,z+v*h/2) for t,v in ((-1,-1),(-1,1),(1,1),(1,-1))]
        l=(index%2)/2+.001
        b=.75-(index//2)/4+.001
        self.face(corners,"Signs",[(l,b),(l,b+.248),(l+.498,b+.248),(l+.498,b)])
    def letters(self,text,x,y,z,w,h,mat,yaw=180):
        # Blender's built-in vector type; extruded channels sit proud of the fascia.
        if text not in lettering:
            curve=bpy.data.curves.new("Glyph","FONT")
            curve.body=text
            curve.resolution_u=3
            curve.extrude=.027
            curve.space_character=1.1
            obj=bpy.data.objects.new("Letters",curve)
            bpy.context.collection.objects.link(obj)
            mesh=obj.to_mesh()
            vs=[tuple(v.co) for v in mesh.vertices]
            lo,hi=[tuple(f(a) for a in zip(*vs)) for f in (min,max)]
            norm=[((a-lo[0])/(hi[0]-lo[0])-.5,(b-lo[1])/(hi[1]-lo[1])-.5,c) for a,b,c in vs]
            lettering[text]=norm,[tuple(reversed(p.vertices[:])) for p in mesh.polygons]
            obj.to_mesh_clear()
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(curve)
        vs,faces=lettering[text]
        c,s=cos(radians(yaw)),sin(radians(yaw))
        pts=[(x+s*a*w+c*f*h,y-c*a*w+s*f*h,z+b*h) for a,b,f in vs]
        for ids in faces:
            self.face([pts[i] for i in ids],mat)
    def save(self,name,collision="solid",folder="Resorts",cull=0):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices,[],self.faces)
        for key in self.slots:
            mesh.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        mesh.polygons.foreach_set("material_index",self.ids)
        uv=mesh.uv_layers.new()
        from array import array
        uv.data.foreach_set("uv",array("f",(val for pair in self.tex for val in pair)))
        mesh.update()
        if name=="Calico":
            import bmesh
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004)
            for f in bm.faces:f.smooth=True
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(cache/("SM_"+name+".fbx")),use_selection=True,
                apply_scale_options="FBX_SCALE_ALL",bake_space_transform=True,object_types={"MESH"},
                mesh_smooth_type="FACE",axis_forward="Y",axis_up="Z",add_leaf_bones=False)
        assets[name]=dict(slots=list(self.slots),collision=collision,folder=folder,cull=cull)
        print("S76 export",name,len(self.vertices),len(self.slots),flush=True)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)

lettering={}

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "probe" in sys.argv:
        g=Part()
        g.box(2,4,3,2,3,6,"Stone")
        g.box(2,4,6.2,3,4,.4,"Ivory")
        g.save("Probe")
        return
    for module in ("Boulevard","Resorts","Outskirts","Dressing","Finish"):
        if "finish" in sys.argv and module!="Finish":continue
        if "core" in sys.argv and module in ("Outskirts","Dressing","Finish"): continue
        __import__(module).build(Part,place,lights)
    if "core" not in sys.argv: assert all(row[0] in assets for row in instances)
    manifest="core" if "core" in sys.argv else "finish" if "finish" in sys.argv else "district"
    (cache/(manifest+".json")).write_text(json.dumps(dict(assets=assets,instances=instances,lights=lights)))
    print("S76 complete",len(assets),len(instances))

if __name__=="__main__":
    main()
