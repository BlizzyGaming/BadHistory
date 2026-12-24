"""Sweeping foothills, a distant road continuation and roof service equipment."""
import random
from math import sin,cos,pi

def build(Part,place,lights):
    g=Part()
    rng=random.Random(500)
    # Non-uniform range spacing, small granite spurs, then long, muted ridgelines.
    n=672
    last=[]
    for j in range(108):
        r=311+j*7.6 if j<28 else 524+(j-28)*17+(j-28)**2*.83
        this=[]
        for k in range(n):
            t=2*pi*k/n
            q=max(abs(sin(t)),abs(cos(t)))
            dist=r*(1+(1/q-1)*max(0,1-j/69))
            x,y=dist*cos(t),dist*sin(t)
            u=t+.018*sin(.0032*r+5*t)+.007*sin(.0062*r-11*t)
            bands=.036*sin(4*u-2)+.008*cos(15*u)+.003*sin(33*u)
            ridge=.06*abs(cos(6*u+.55))+.035*sin(12*u-2)**2+.017*sin(31*u+.4)+.009*sin(68*u)+.004*sin(147*u)
            d=max(0,r-385)
            h=d*(.057+bands+ridge+.037*cos(r*.004+5*t)+.017*sin(.008*r+17*u))
            if j<28:
                h=-.36+max(0,r-348)*(.04+.11*abs(sin(11*t+r*.011))+.043*sin(37*t))*min(1,abs(sin(4*t))*1.7)
            else:
                h+=min(1,d/400)*rng.uniform(-2,2)
            if r>3400:h*=max(.38,1-(r-3400)/4000)
            this.append((x,y,h))
        if last:
            for k in range(n):
                a,b,c,d=last[k-1],this[k-1],this[k],last[k]
                mat="Sand" if j<28 else "Rock"
                g.tri(a,b,c,mat)
                g.tri(a,c,d,mat)
        last=this
    g.save("Calico",folder="Mojave")
    place("Calico")
    g=Part()
    for x in (-124,0,124):
        w=8 if x else 12
        def corner(k,s,z=0):
            a=max(0,k-1)
            return (x+a*a*.26+s,331+10*k,.033+.125*a+z)
        for k in range(25):
            g.quad(corner(k,-w),corner(k,w),corner(k+1,w),corner(k+1,-w),"Road")
            for s in (-w+.34,-.14,.14,w-.34):
                g.quad(corner(k,s-.065,.01),corner(k,s+.065,.01),corner(k+1,s+.065,.01),corner(k+1,s-.065,.01),
                       "Yellow" if abs(s)<1 else "Line")
            for side in (-1,1):
                if k<18:
                    g.bar(corner(k,side*(w+.56)),corner(k,side*(w+.56),.9),.08,"Steel",6)
                    g.bar(corner(k,side*(w+.56),.79),corner(k+1,side*(w+.56),.79),.13,"Metal",6)
        for side in (-1,1):
            # Gravel shoulders cover the outer square road-slab margin.
            g.box(x+side*(w+24),343.4,.038,47.97,18.86,.071,"Sand")
    for sign in (-1,1):
        g.box(sign*64,343.4,.038,8,18.86,.071,"Sand")
        g.box(sign*266.25,343.4,.04,172.5,18.86,.071,"Sand")
    for k in range(106):
        x=rng.uniform(-326,326)
        y=rng.uniform(296,406)
        if min(abs(x),abs(abs(x)-124))<22:continue
        s=rng.uniform(.4,2.6)
        g.bar((x,y,-.35),(x-.37*s,y+.41*s,s*.52),s,"Gravel",7,s*.6)
    g.save("Foothills",folder="Mojave")
    for k in range(4):place("Foothills",yaw=k*90)
    g=Part()
    for x in (-2.25,2.25):
        g.box(x,0,.28,3.44,6.3,.56,"Steel")
        g.box(x,0,1.24,3.24,6.11,1.56,"Metal")
        for y in (-1.47,1.47):
            g.bar((x,y,2),(x,y,2.23),1.24,"Steel",16)
            g.bar((x,y,2.23),(x,y,2.26),1.12,"Black",16)
            for k in range(-4,5):
                g.box(x+k*.21,y,2.27,.034,1.6,.05,"Metal")
        for j in range(7):
            g.box(x,-3.09,.79+.157*j,3.16,.13,.08,"Steel")
        g.bar((x,3.1,.83),(x,5.1,.83),.26,"Chrome")
        g.bar((x,5.1,.83),(x,5.1,-.07),.26,"Chrome")
    g.save("Chillers",folder="Resorts",cull=190)
    for sx in (-1,1):
        for sy in (-1,1):
            for x,y in ((34,28),(58,82)):
                place("Chillers",sx*x,sy*y,10.19,90*sy)
    # Dry low vegetation clusters instead of isolated discs on the sand lots.
    g=Part()
    for i in range(46):
        x,y=rng.uniform(-6,6),rng.uniform(-3,3)
        r=rng.uniform(.11,.55)
        g.bar((x,y,-.09),(x+.13,y-.16,r*.64),r,"Gravel" if i%4 else "Tan",6,r*.55)
        for j in range(6):
            dx,dy=rng.uniform(-.56,.56),rng.uniform(-.56,.56)
            g.tri((x-.1,y-.04,0),(x+.1,y+.07,0),(x+dx,y+dy,rng.uniform(.2,.85)),"DryLeaf" if j%2 else "LeafDark")
    g.save("Scrub","none","Landscaping",190)
    for sx in (-1,1):
        for sy in (-1,1):
            for i in range(45):
                x=rng.uniform(23,324)
                y=rng.uniform(141,320)
                if abs(x-124)<19 or min(abs(y-j) for j in (158,192,232,270))<11 and x<119:continue
                place("Scrub",x*sx,y*sy,.135,rng.randint(0,360))
            for x in (190,255,276,303,318):
                for y in (18,57,74,110):
                    place("Scrub",sx*x,sy*y,.135,rng.randint(0,360))
