"""Parameterised PBR finishes and illuminated painted sign cabinets for UE."""
import runpy
from pathlib import Path
import unreal as u
lib=runpy.run_path(str(Path(__file__).with_name("Import.py")))
assets,root,ed,tools=map(lib.get,("assets","root","ed","tools"))
folder=root+"/Materials"
textures=root+"/Textures/T_"
P=u.MaterialProperty
def color(value):
    return u.LinearColor(*value,1)
def lookup(name):
    return assets.load_asset(folder+"/"+name) if assets.does_asset_exist(folder+"/"+name) else None
def parent(name,foliage=False,art=False):
    mat=lookup(name)
    if mat and not globals().get("redraw"): return mat
    if not mat:
        mat=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    ed.delete_all_material_expressions(mat)
    mat.set_editor_property("two_sided",foliage)
    def node(cls,x,y,**kw):
        n=ed.create_material_expression(mat,getattr(u,"MaterialExpression"+cls),x,y)
        for k,v in kw.items(): n.set_editor_property(k,v)
        return n
    def param(name,v,x,y):
        if isinstance(v,tuple):
            return node("VectorParameter",x,y,parameter_name=name,default_value=color(v))
        return node("ScalarParameter",x,y,parameter_name=name,default_value=float(v))
    def image(ch,x,y):
        t=assets.load_asset(textures+("Signs" if art else "Plaster")+"_"+ch)
        assert t,ch
        sampler=dict(N="NORMAL",R="MASKS").get(ch,"COLOR")
        return node("TextureSampleParameter2D",x,y,parameter_name=ch,texture=t,
                    sampler_type=getattr(u.MaterialSamplerType,"SAMPLERTYPE_"+sampler))
    def multiply(a,b,y,pin=""):
        mul=node("Multiply",-330,y)
        assert ed.connect_material_expressions(a,pin,mul,"A")
        assert ed.connect_material_expressions(b,"",mul,"B")
        return mul
    def link(n,p,pin=""):
        assert ed.connect_material_property(n,pin,getattr(P,"MP_"+p)),p
    link(multiply(image("D",-1000,-520),param("Tint",(1,1,1),-690,-375),-400,"RGB"),"BASE_COLOR")
    link(param("Metallic",0,-350,-180),"METALLIC")
    if not art:
        link(multiply(image("R",-950,-60),param("Rough",1,-680,0),-40,"R"),"ROUGHNESS")
        link(image("N",-500,350),"NORMAL","RGB")
        link(multiply(param("Glow",(0,0,0),-920,200),param("Power",0,-650,210),190),"EMISSIVE_COLOR")
    else:
        link(param("Rough",.35,-350,0),"ROUGHNESS")
        link(multiply(image("E",-940,165),param("Power",4,-660,165),165,"RGB"),"EMISSIVE_COLOR")
    ed.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    return mat

surface=parent("M_DesertPBR")
leaves=parent("M_FoliagePBR",True)
averages=dict(Walk=(106,99,88),Road=(90,90,84),Lot=(70,56,47),Marble=(137,109,87),
              Plaster=(142,136,123),Sand=(136,107,82),Rock=(80,79,28),Bark=(132,118,104),
              Metal=(128,131,134),Stone=(141,126,108),Glass=(133,133,133))
def finish(name,base,rgb,rough=1,metal=0,power=0):
    art=base=="Signs"
    mat=parent("M_Frontage") if art else leaves if name in ("Leaf","LeafDark","LeafLight","DryLeaf","Yucca","Cactus") else surface
    inst=lookup("MI_"+name)
    if not inst:
        inst=tools.create_asset("MI_"+name,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    ed.set_material_instance_parent(inst,mat)
    pix=bytes.fromhex(rgb)
    tint=tuple((c/a)**2.2 for c,a in zip(pix,averages.get(base,(255,255,255))))
    ed.set_material_instance_vector_parameter_value(inst,"Tint",color(tint))
    if not art:
        ed.set_material_instance_vector_parameter_value(inst,"Glow",color(tuple((c/255)**2.2 for c in pix)))
    for k,v in (("Power",power),("Metallic",metal),("Rough",rough)):
        ed.set_material_instance_scalar_parameter_value(inst,k,v)
    for ch in ("DE" if art else "DNR"):
        tex=assets.load_asset(textures+base+"_"+ch)
        assert tex and ed.set_material_instance_texture_parameter_value(inst,ch,tex),(name,ch)
    ed.update_material_instance(inst)
    assert assets.save_loaded_asset(inst,False)

for name,rgb in dict(Road="504E4D",Lot="615955",Stone="AA6C46",Walk="BFB29F",Marble="CCAE91",
                     Sand="BE9065",Rock="745E55",Bark="665040").items():
    finish(name,name,rgb,.78 if name=="Marble" else 1)
for name,rgb in dict(Ivory="E8D6AE",Pink="D89988",Tan="CA9C6F",Brick="893F2D",Brown="4F3023",
    Sage="92AA9C",Coral="BE4D40",Teal="227B83",Plum="582A45",Ochre="DB9639",Black="201E22",
    Rubber="1A1817",Cream="F5E7C2",Blue="244B61",Leaf="516535",LeafDark="304526",LeafLight="829151",
    DryLeaf="957244",Cactus="506647",Yucca="62816A",Gravel="836656",Shadow="363136").items():
    finish(name,"Sand" if name=="Gravel" else "Plaster",rgb)
for name,rgb in dict(Line="D4CDB6",Yellow="E7AE38",Red="A83523",Patch="393737",Wear="454342").items():
    finish(name,"Road",rgb)
for name,rgb,rough,metal in (("Chrome","BEC3BE",.57,.92),("Steel","625E57",.95,.73),
        ("Bronze","BE8740",.65,.65),("Metal","8B857D",.98,.8),("Copper","AD5735",.69,.65),
        ("CarGold","A66A24",.35,.47),("CarMint","649D95",.4,.4),("CarWine","6F2225",.34,.41),
        ("CarBlue","315170",.4,.41),("CarIvory","E1C9A2",.38,.3)):
    finish(name,"Metal",rgb,rough,metal)
for name,rgb,rough,metal,power in (("Glass","253C47",.57,.36,0),("Smoke","44352E",.56,.35,0),
        ("Mirror","4B656D",.46,.48,0),("GoldGlass","926442",.57,.43,0),("Curtain","DFA365",1.2,.1,.14),
        ("Lit","FFBD72",1,.12,.48),("Tail","961F0D",.8,.1,.05),("Headlamp","DED6B3",.5,.52,0),
        ("Amber","EF8319",.9,.16,.14),("Neon","FF3920",.9,.1,3),("Ice","40F7FF",.95,.1,1.8),
        ("Rose","FF4183",1,.1,2.3),("Gold","FF9B21",.8,.12,2.3),("Bulb","FFCD82",1,.02,2.5)):
    finish(name,"Glass",rgb,rough,metal,power)
if assets.does_asset_exist(textures+"Signs_E"):
    finish("Signs","Signs","FFFFFF",.52,.05,2.25)
lib["log"]("materials complete")
