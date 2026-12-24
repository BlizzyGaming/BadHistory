"""Street furniture, electricity distribution, landscape beds and parked set dressing."""
import random
from math import cos,sin,pi
import Parked,Botany

def build(Part,place,lights):
    rng=random.Random(6111976)
    for i,m in enumerate(("CarMint","CarWine","CarGold","CarBlue","CarIvory")):
        g=Part()
        Parked.car(g,m,i%2)
        g.save("Cruiser"+str(i),folder="MotorCourts",cull=135)
    for i in range(3):
        g=Part()
        Botany.palm(g,0,0,0,[8,10.6,7][i],613+i,fan=i!=0)
        g.save("Palm"+str(i),folder="Landscaping",cull=245)
    for n,f,h in (("Spines",Botany.agave,.86),("Brush",Botany.bush,1.35),("Cactus",Botany.cactus,2.87)):
        g=Part()
        f(g,0,0,0,h,113)
        g.save(n,"none","Landscaping",95 if n=="Spines" else 155)
    g=Part()
    g.box(0,0,.21,2.12,5.1,.42,"Stone")
    g.box(0,0,.47,2.23,5.24,.12,"Ivory")
    g.box(0,0,.54,1.94,4.96,.06,"Gravel")
    for j in (-1,1):
        Botany.agave(g,.29,j*1.33,.52,.81,53+j)
        Botany.agave(g,-.43,j*1.91,.52,.59,32+j)
        Botany.bush(g,-.34,j*.91,.52,.87,98+j)
    g.save("Planter",folder="Landscaping",cull=119)
    g=Part()
    g.bar((0,0,0),(0,0,.72),.24,"Steel",10,.17)
    g.bar((0,0,.72),(0,0,8.16),.135,"Metal",10,.078)
    for a in range(6):
        f=lambda j:(1.85*(1-cos(j*pi/12)),0,8.16+1.59*sin(j*pi/12))
        g.bar(f(a),f(a+1),.076,"Metal",8)
    g.bar((1.85,0,9.75),(3.12,0,9.75),.077,"Steel")
    g.box(3.4,0,9.74,1.21,.48,.18,"Metal")
    g.box(3.49,0,9.61,.83,.42,.119,"Bulb")
    g.save("Cobra",folder="Street",cull=222)
    g=Part()
    # Painted timber slats, rolled steel end frames and a waste bin.
    for s in (-1,1):
        g.box(0,s*.78,.24,.58,.087,.46,"Steel")
        g.bar((.24,s*.78,.27),(.36,s*.78,1.03),.04,"Steel")
        g.box(0,s*.78,.69,.56,.063,.056,"Steel")
    for k in range(6):
        g.box(-.25+k*.098,0,.478,.087,1.88,.051,"Brown")
    for k in range(3):
        g.box(.28+k*.023,0,.706+.112*k,.063,1.9,.088,"Tan")
    g.bar((0,1.53,0),(0,1.53,.86),.31,"Teal",18)
    g.bar((0,1.53,.86),(0,1.53,.94),.33,"Metal",18)
    g.bar((0,1.53,.94),(0,1.53,.95),.22,"Black",18)
    g.save("Bench",folder="Street",cull=72)
    g=Part()
    for s in (-1,1):
        g.box(0,s*.39,1.06,.67,.055,2.12,"Chrome")
        g.box(0,s*.39,1.38,.59,.064,.95,"Mirror")
    g.box(.32,0,1.1,.12,.82,2.2,"Blue")
    g.box(0,0,2.27,.84,.92,.32,"Teal")
    g.letters("PHONE",-.433,0,2.28,.72,.158,"Bulb")
    g.box(.11,0,1.37,.19,.48,.73,"Steel")
    g.box(-.03,-.13,1.39,.1,.081,.38,"Black")
    g.bar((-.018,.077,1.41),(-.064,.077,1.41),.091,"Chrome",12)
    g.save("Payphone",folder="Street",cull=82)
    g=Part()
    g.bar((0,0,0),(0,0,.75),.149,"Red",10)
    for z in (.08,.36,.67):
        g.bar((0,0,z),(0,0,z+.061),.184,"Metal",12)
    g.bar((0,0,.74),(0,0,.89),.18,"Red",12,.065)
    g.bar((0,-.266,.52),(0,.266,.52),.104,"Red",10)
    g.bar((-.24,0,.54),(0,0,.54),.115,"Chrome",10)
    g.save("Hydrant",folder="Street",cull=72)
    g=Part()
    g.bar((0,0,0),(0,0,11),.172,"Bark",10,.112)
    for h in (8.75,10.25):
        g.box(0,0,h,3.26,.16,.18,"Brown")
        for x in (-1.35,-.65,.65,1.35):
            g.bar((x,0,h+.1),(x,0,h+.31),.093,"Sage")
            for i in range(6):
                p=lambda k:(x,5*k,h+.26-.67*sin(k*pi/6))
                g.bar(p(i),p(i+1),.018,"Black",4)
    g.bar((.41,0,7.06),(.41,0,8.12),.32,"Metal",10)
    g.save("Utility",folder="Street",cull=200)
    g=Part()
    g.bar((0,0,0),(0,0,3.15),.056,"Steel")
    for i,word in enumerate(("THE STRIP","PARADISE RD")):
        g.box(0,0,2.67+i*.37,.057 if i==0 else 1.67,1.67 if i==0 else .057,.327,"Teal")
        for s in (-1,1):
            g.letters(word,.045*s*(1-i),.045*s*i,2.67+i*.37,1.42,.193,"Ivory",90*i+(0 if s>0 else 180))
    g.save("StreetBlade",folder="Street",cull=100)
    for sx in (-1,1):
        for sy in (-1,1):
            place("StreetBlade",sx*13,sy*12,.14)
            for k in (18,36,72,85,104):
                x,y=sx*18.2,sy*k
                place("Planter",x,y,.136)
                place("Palm"+str(rng.randrange(3)),x,y,.43,rng.randrange(360),rng.uniform(.87,1.17))
            for k in (20,42,60,81,103,145,173):
                place("Cobra",sx*12.78,sy*k,.14,180 if sx==1 else 0)
                if k in (20,60,103):lights.append((sx*9.25,sy*k,9.31,"FFB968",3400,15))
            for k in (27,50,90):
                place("Bench",sx*13.15,sy*k,.132,180 if sx==1 else 0)
            place("Payphone",sx*18.1,sy*76.6,.14,180 if sx==-1 else 0)
            for k in (16,58,96):
                place("Hydrant",sx*12.84,sy*k,.136)
            for k in (18,39,57,76,99):
                place("Palm"+str(rng.randrange(3)),sx*66.7,sy*k,.13,rng.randrange(360))
                # Leave BP_VegasMode's (+94,+61) Silverline door clearance.
                place("Cobra",sx*93,sy*(k+4)+(6 if sx==sy==1 and k==57 else 0),.12,90*sy)
            for k in (23,60,91,117,148,179):
                place("Cobra",sx*133,sy*k,.135,180 if sx==1 else 0)
            for k in (22,39,56,78,99,139,167,196):
                place("Palm"+str(rng.randrange(3)),sx*k,sy*9.34,.13,rng.randrange(360),rng.uniform(.8,1.1))
            for k in range(7):
                place("Cactus",sx*(23+rng.uniform(-1,2)),sy*(92+3*k),.124,rng.randrange(360),rng.uniform(.47,1))
            for k in (145,163,178,205,233):
                place("Palm"+str(rng.randrange(3)),sx*19.5,sy*k,.13,rng.randrange(360),rng.uniform(.76,1.32))
        for k in range(-240,240,30):
            place("Utility",sx*114.55,k+4,.13)
            place("Utility",k+4,sx*135.69,.14,-90)
