"""The low commercial belt, frontage roads, utility yards and a continuous Mojave basin."""
import random

def basin(Part,place):
    rng=random.Random(723)
    # Service berms and gravel beyond the playable road returns.
    g=Part()
    for k in range(65):
        x=rng.uniform(-310,310)
        y=rng.uniform(258,319)
        if min(abs(x),abs(abs(x)-124))<17: continue
        radius=rng.uniform(2,14)
        g.bar((x,y,0),(x+rng.uniform(-2,2),y+1,.38*radius),radius,"Sand",8,radius*.17)
    g.save("Berms",folder="Mojave")
    for a in range(4): place("Berms",yaw=90*a)

def retail(g,i):
    paint,accent,letter=[("Coral","Ivory","Neon"),("Teal","Cream","Ice"),("Tan","Brick","Gold"),
        ("Blue","Sage","Bulb"),("Ochre","Brown","Neon"),("Sage","Ivory","Rose")][i]
    names=["LUCKY SLICE","SUNDIAL","CANYON DRUG","DUSTY RECORDS","ACE GARAGE","THE OASIS"]
    b=g.box
    h=6.47 if i==1 else 5.65
    b(0,0,h/2,17,30,h,accent)
    b(0,0,.37,17.3,30.3,.74,"Stone")
    b(0,0,h+.12,18.4,31.44,.28,paint)
    b(0,0,h+.32,18.12,31,.16,accent)
    for s in (-1,1):
        for j in range(-2,3):
            b(j*3.14,s*15.05,2.08,2.77,.16,1.8,"Smoke")
            b(j*3.14,s*15.27,3.18,3.18,.61,.22,paint)
    for j in range(-4,5):
        y=j*3.25
        b(-8.56,y,1.78,.27,3.11,2.83,"Smoke" if i%2 else "Mirror")
        b(-8.81,y+1.61,2.08,.58,.24,4.16,paint)
        b(-8.73,y,1.77,.12,.073,2.87,"Chrome")
        b(-8.73,y,2.66,.12,3.19,.093,"Chrome")
        if i==4:
            b(-8.88,y,1.68,.18,3.09,3.36,"Metal")
            for k in range(6):b(-8.99,y,.21+k*.52,.08,3,.042,"Steel")
        if i==1:
            b(-8.75,y,4.92,.56,2.12,1.32,"Glass" if j%2 else "Curtain")
            b(-9.8,y,4.33,.11,.11,1.24,"Ivory")
    b(-9.51,0,3.48,2.35,31,.38,paint)
    b(-10.71,0,3.51,.11,31,.058,letter)
    b(-9.15,0,h-.92,1.38,22,1.97,paint)
    g.letters(names[i],-9.95,0,h-.9,18.3,1.4,letter)
    for j in (1,4):
        b(j,-5,h+.98,2.46,3.07,1.45,"Steel")
        for k in range(6):b(j-1.24,-5,h+.61+.16*k,.06,2.95,.08,"Metal")
    if i in (0,1):
        b(-6,7,h+4,.51,13,6.7,paint)
        g.poster(-6.29,7,h+4,12.6,6.3,180,6+i)
        for k in range(2):b(-6,3+k*8,h+.67,.23,.23,1.36,"Steel")
    if i==5:
        g.bar((-8,-12,1),(-8,-12,8.8),3.28,"Teal",24)
        for k in (6.7,7.2,7.7,8.2):
            g.bar((-8,-12,k),(-8,-12,k+.12),3.34,"Rose",24)

def build(Part,place,lights):
    basin(Part,place)
    rng=random.Random(2176)
    for i in range(6):
        g=Part()
        retail(g,i)
        g.save("Shop"+str(i),folder="MotorCourts",cull=390)
    for a in (-1,1):
        for b in (-1,1):
            place("Shop"+str({(1,-1):0,(-1,1):1,(-1,-1):3,(1,1):5}[a,b]),a*38,b*158,.13,0 if a>0 else 180)
            place("Shop"+str(2 if a*b>0 else 4),a*161,b*32,.13,0 if a>0 else 180)
            place("Shop"+str(5 if a*b<0 else 3),a*157,b*95,.13,0 if a>0 else 180)
            # Walk-up shops across the rear of the resort.
            place("Shop"+str({(1,-1):2,(-1,1):5,(-1,-1):0,(1,1):3}[a,b]),a*44,b*101,.13,90*b)
    g=Part()
    for variant in range(3):
        x=variant*20
        b=g.box
        finish=("Ivory","Pink","Sage")[variant]
        b(x,0,1.83,16,14,3.66,finish)
        b(x,0,3.77,16.9,15,.36,"Brick" if variant!=2 else "Tan")
        b(x,-7.14,1.39,1.12,.32,2.75,"Brown")
        b(x,-8.2,3.04,12,2.61,.29,finish)
        for s in (-1,1):
            b(x+s*4.17,-7.22,1.82,4.8,.46,1.73,"Glass" if s==-1 else "Curtain")
            b(x+s*5,-9,1.5,.21,.21,3,"Steel")
            b(x+s*8.02,0,1.66,.16,4.2,1.4,"Smoke")
            b(x+s*4.21,7.02,1.84,2.4,.16,1.46,"Smoke")
        b(x+5.41,4,4.45,1.2,1.61,1.46,"Stone")
        b(x+9.8,0,.65,.16,22,1.3,"Tan")
    g.save("RanchHomes",folder="MotorCourts",cull=430)
    for sx in (-1,1):
        for sy in (-1,1):
            for y in (155,192,232,270):
                place("RanchHomes",sx*66,sy*y,.12,0,scale=(sx,sy,1))
            for y in (157,198,244,288):
                for x in (163,245):
                    place("RanchHomes",sx*x,sy*y,.13,scale=(sx,sy,1))
            for y in (31,92):
                place("RanchHomes",sx*208,sy*y,.13,scale=(sx,sy,1))
            for y in (210,258):
                place("Shop"+str(rng.randrange(6)),sx*37,sy*y,.13,0 if sx>0 else 180)
            for k in range(28):
                x,y=rng.uniform(24,305),rng.uniform(17,309)
                if max(x,y)<142 or min(abs(x-124),abs(y-124))<14: continue
                place("Brush",sx*x,sy*y,.12,rng.randrange(360),rng.uniform(.8,2.1))
                place("Spines",sx*(x+.83),sy*(y+.61),.12,rng.randrange(360))
