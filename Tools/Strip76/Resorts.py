"""Four mid-century resorts. Local +X runs away from the boulevard."""
from math import sin,cos,pi
import random

hotels=[
    ("CopperComet","COPPER COMET",1,-1,"Copper","Neon","Gold","Ivory",14),
    ("Mariposa","MARIPOSA",-1,-1,"Plum","Rose","Bulb","Pink",10),
    ("Cardenal","EL CARDENAL",-1,1,"Brick","Gold","Neon","Ivory",7),
    ("BlueMesa","BLUE MESA",1,1,"Teal","Ice","Gold","Ivory",17)]

def star(g,x,y,z,r,mat):
    for i in range(12):
        a=i*pi/6
        h=r*(1 if i%3==0 else .65 if i%2==0 else .48)
        g.bar((x,y,z),(x,y+h*sin(a),z+h*cos(a)),r*.063,mat,5,.014)
    g.bar((x+.08,y,z),(x-.14,y,z),r*.21,"Bulb",14)

def pylon(g,i,paint,tube,line):
    b=g.box
    w=11.6 if i!=2 else 10.4
    z=14.7 if i in (0,3) else 13.2
    b(0,0,.34,2.55,4.9,.68,"Stone")
    for s in (-1,1):
        g.bar((0,s*1.45,.68),(0,s*2.55,z+3.3),.24,"Bronze",12,.43)
        g.bar((-.27,s*1.45,.68),(-.32,s*2.55,z-2),.047,tube)
        b(0,s*3.8,8.1,.42,.32,6.05,paint)
        b(-.23,s*3.8,8.1,.06,.047,6.03,line)
    b(0,0,8.3,1.02,8.6,4.45,paint)
    b(0,0,8.3,1.09,8.34,4.16,"Bronze")
    b(0,0,z,1.22,w+.7,w/2+.65,paint)
    b(0,0,z,1.36,w+.34,w/2+.34,"Bronze")
    for s in (-1,1):
        yaw=0 if s>0 else 180
        g.poster(.694*s,0,z,w,w/2,yaw,i)
        g.poster(.557*s,0,8.3,8,4,yaw,5 if i%2==0 else 4)
        for edge in (-1,1):
            b(.69*s,0,z+edge*(w/4+.1),.09,w+.24,.075,tube)
            b(.69*s,edge*(w/2+.12),z,.09,.07,w/2+.19,line)
            for j in range(22):
                b(.64*s,-4+j*8/21,8.3+edge*2.12,.11,.108,.112,"Bulb")
    if i==0:
        for k in range(3):
            g.bar((0,-5,z+3.18+k*.31),(0,3.8,z+4.6+k*.31),.1,("Neon","Gold","Bulb")[k])
        for s in (-1,1):star(g,.48*s,3.7,z+4.87,3.12,"Gold")
    elif i==1:
        for s in (-1,1):
            for j in range(4):
                g.bar((0,0,z+2.8),(0,s*(1.5+j*1.22),z+6.6-j*.86),.18,("Rose","Gold")[j%2],8,.038)
            g.bar((0,s*5.9,z-2.15),(0,s*7,z+4.42),.23,"Rose",8,.06)
    elif i==2:
        for s in (-1,1):
            g.bar((0,s*5.7,z+2.87),(0,0,z+5.5),.22,"Brick")
            g.bar((-.19,s*5.7,z+2.87),(-.19,0,z+5.5),.068,"Gold")
        star(g,-.22,0,z+3.8,1.4,"Gold")
    else:
        for j in range(-4,5):
            h=1.75+(4-abs(j))*.75
            b(0,j*1.25,z+3+h/2,1.02,1.18,h,"Teal")
            b(0,j*1.25,z+3+h,1.06,1.22,.105,"Ice")
            b(-.53,j*1.25,z+3+h/2,.06,.07,h,"Gold")

def entrance(g,i,word,paint,tube,line,wall):
    b=g.box
    b(46,0,4.72,34,74,9.44,wall)
    b(45.9,0,.43,34.4,74.35,.86,"Stone")
    b(46,0,9.61,35,75,.42,paint)
    b(46,0,9.94,35.2,75.2,.26,"Ivory")
    for s in (-1,1):
        for j in range(9):
            x=30.85+j*3.74
            b(x,s*37.08,3.1,3.39,.18,4.5,"Smoke" if i==2 else "Glass")
            b(x+1.71,s*37.21,4.46,.42,.54,8.85,paint)
            b(x,s*37.22,5.67,3.7,.63,.28,"Bronze")
        b(46,s*37.32,8.8,34,.14,.135,tube)
        g.letters(word,46,s*37.2,7.42,19,1.88,line,90*s)
        for j in range(6):
            b(63.06,s*(5+j*5.12),2.1,.18,3.4,4,"Metal")
            for h in (1,2,3):b(63.17,s*(5+j*5.12),h,.09,3.4,.05,"Steel")
        b(63.48,s*17,5.23,1.12,32,.25,paint)
    # Aluminium storefront framed by masonry piers, pairs of brass push doors.
    for j in range(-9,10):
        y=j*3.85
        door=abs(j)<=1 or abs(j)==7
        b(28.86,y,2.52,.29,3.7,4.97,"Glass" if door else ("Smoke","Mirror","GoldGlass","Glass")[i])
        b(28.64,y,3.26,.18,3.7,.15,"Bronze")
        b(28.64,y,.21,.21,3.7,.42,"Bronze" if door else "Stone")
        for k in (-1,1):
            b(28.59,y+k*1.84,2.55,.27,.12,5.1,"Bronze")
            b(28.57,y+k*.058,1.63,.19,.091,3.25,"Bronze")
            if door:
                b(28.39,y+k*.21,1.39,.115,.085,1.03,"Chrome")
                b(28.44,y+k*.89,1.06,.1,1.5,.09,"Chrome")
        b(28.12,y+1.93,4.55,1.37,.44,9.1,"Stone" if i==2 else paint)
        b(27.4,y+1.93,4.59,.1,.065,8.68,line)
        if not door:
            b(28.26,y,1.02,.82,3.42,1.77,"Stone")
        if i==2:
            for k in range(12):
                a=pi*k/12
                f=lambda t:(27.37,y+1.94*cos(t),4.6+1.94*sin(t))
                g.bar(f(a),f(a+pi/12),.2,"Ivory",6)
    b(28,0,7.46,1.46,74,2.99,paint)
    for z,m in [(5.42,line),(5.72,tube),(9.13,line)]:
        b(27.13,0,z,.22,74,.105,m)
    for s in (-1,1):
        g.letters(("CASINO","SUPPER CLUB")[int(s>0)],27.12,24*s,7.38,16,1.76,"Bulb")
        for k in range(48): b(27.03,s*(12+k*.51),6.22,.14,.12,.11,"Gold")
        for v in (-1,1):
            g.bar((20.8,s*8.5,.22),(21.35,s*8.5+v*2.33,5.59),.21,"Bronze",12,.135)
        b(20.8,s*8.5,.41,.92,.92,.82,"Stone")
    # Projecting hotel porte-cochere with illuminated soffit.
    b(23.64,0,5.75,9.5,23,.93,paint)
    for z,m in [(5.28,line),(5.55,tube),(6.22,"Bronze")]:
        b(23.59,0,z,9.58,23.12,.108,m)
    for k in range(8):
        b(19.4+k*1.04,0,5.19,.061,22.7,.055,"Bulb")
    b(19.57,0,7.81,1.12,22,3.36,paint)
    g.letters(word,18.84,0,7.97,20,2.2,tube)
    g.letters("HOTEL   •   CASINO",18.8,0,6.62,9,.37,"Bulb")
    for s in (-1,1):
        star(g,18.9,s*11.48,8.1,1.74,line)
        b(24.4,s*11.4,5.89,8.42,.38,.93,paint)
    b(27.08,0,.037,3.47,22,.07,"Marble")
    for j in range(14):
        b(25.73,-9.75+j*1.5,.54,.19,.19,1.04,"Bronze")

def tower(g,i,word,paint,tube,line,wall,floors,rng):
    b=g.box
    # Bar, stepped wings, paired mission towers and split curtain-wall slab.
    wings=[[(47,0,58,14)],[(46,-17,25,8),(49,9,26,11),(46,27,10,7)],
           [(45,-21,15,8),(45,21,15,8),(49,0,27,5)],[(46,-13,28,17),(51,14,25,14)]][i]
    for x,y,d,n in wings:
        h=3.18*n
        top=h+10
        bays=round(d/3.62)
        pitch=d/bays
        b(x,y,10+h/2,16,d,h,wall if i!=3 else "Blue")
        for s in (-1,1):
            for f in range(n):
                z=10+f*3.18
                for j in range(bays):
                    yy=y-d/2+(j+.5)*pitch
                    glass=rng.choices([("Smoke","Glass","GoldGlass","Mirror")[i],"Curtain","Glass","Lit"],[9,3,2,1])[0]
                    b(x+s*8.07,yy,z+1.62,.16,pitch-(.15 if i!=2 else .82),2.41 if i!=2 else 1.97,glass)
                    b(x+s*8.18,yy+.31,z+1.62,.08,.073,2.43 if i!=2 else 1.98,"Bronze")
                b(x+s*8.35,y,z+.22,1 if i!=3 else .68,d+.36,.35,paint if i==1 else wall)
                if i==1:
                    for hh in (.6,1.13):
                        b(x+s*8.94,y,z+hh,.067,d,.066,"Bronze")
                if i==3:
                    b(x+s*8.26,y,z+2.99,.28,d,.42,"Teal")
                for side in range(3):
                    b(x-5.34+side*5.34,y+s*(d/2+.06),z+1.64,4.33,.15,1.95,"Smoke" if i!=3 else "Mirror")
            for j in range(bays+1):
                yy=y-d/2+j*pitch
                b(x+s*8.45,yy,10+h/2,.97,.29,h+.39,wall if i!=3 else "Steel")
                if (i==0 and j%3==0) or (i==3 and j in (0,bays)):
                    b(x+s*8.99,yy,10+h/2,.11,.1,h,tube)
            for j in (-1,1):
                b(x+j*7.51,y+s*(d/2+.35),10+h*.5,1.48,1.08,h+.72,paint)
                b(x+j*7.51,y+s*(d/2+.93),10+h*.5,.23,.1,h,line)
        b(x,y,top+.36,18.6,d+1.25,.81,paint)
        b(x,y,top+.81,18.8,d+1.43,.115,line)
        b(x+1,y,top+2.12,9,d*.54,2.63,wall)
        for k in range(4):
            b(x-3.53,y,top+1.4+k*.42,.24,d*.46,.23,"Steel")
        if i==2:
            # Barrel-tiled hipped roof and octagonal lanterns.
            for j in range(12):
                b(x,y,top+.99+j*.18,18.4-j*1.17,d+1-j*.69,.23,"Brick" if j%2 else "Coral")
            if n==8:
                g.bar((x,y,top+2.6),(x,y,top+6.5),2.9,"Ivory",8)
                g.bar((x,y,top+6.45),(x,y,top+9.9),3.61,"Copper",8,.18)
        if i==0:
            for j in range(8):
                g.bar((x-8,y-26+j*7.41,top+.86),(x-11,y-26+j*7.41,top+4.1),.39,"Ivory",6,.15)
    x,y,d,n=max(wings,key=lambda v:v[-1])
    z=10+3.18*n
    w=(36,22,23,24)[i]
    if i==2:y=0;z=28
    for j in range(7):
        b(x-7,y+(j-3)*w/7,z+2.5,.21,.23,4.58,"Steel")
    b(x-7.6,y,z+3.83,.69,w+1.42,4.68,paint)
    g.letters(word,x-8.23,y,z+3.86,w,3.06,line)
    for j in (-1,1):
        b(x-8,y,z+3.83+j*2.21,.12,w+1,.105,tube)
    if i==0:star(g,x-8.5,22,z+4.4,5.6,"Neon")
    if i==3:
        g.bar((x,y,z+3),(x,y,z+14),.24,"Steel",8,.08)
        g.bar((x,y,z+14),(x,y,z+14.45),.16,"Neon")

def build(Part,place,lights):
    for i,(name,word,sx,sy,paint,tube,line,wall,floors) in enumerate(hotels):
        yaw=0 if sx==1 else 180
        y=54*sy
        g=Part()
        entrance(g,i,word,paint,tube,line,wall)
        g.save(name+"Hall")
        place(name+"Hall",0,y,.12,yaw)
        g=Part()
        tower(g,i,word,paint,tube,line,wall,floors,random.Random(i))
        g.save(name+"Tower")
        place(name+"Tower",0,y,.12,yaw)
        g=Part()
        pylon(g,i,paint,tube,line)
        g.save(name+"Pylon",folder="Neon")
        place(name+"Pylon",sx*20.7,sy*(26 if i in (0,2) else 29),.13,yaw+sx*sy*47)
        for off in (-7,0,7):
            lights.append((sx*23,y+off,4.98,"FFC078",1900,7))
        lights.append((sx*17.8,y,7.5,("FF421F","FF3786","FF8B2D","24BDFF")[i],4500,12))
        lights.append((sx*18,sy*27,7.35,("FF8228","E32183","FF7737","33EFFF")[i],2600,10))
