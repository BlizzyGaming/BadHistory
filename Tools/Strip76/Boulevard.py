"""Six roads follow BP_TrafficManager's 48 directed lanes; no road collision on paint."""
from math import sin,cos,pi
import random

def build(Part,place,lights):
    rng=random.Random(827)
    g=Part()
    # Continuous pavement; avoid seams under the Chaos wheel raycasts.
    g.box(0,0,-.18,705,705,.36,"Road")
    g.save("Pavement",folder="Highway")
    place("Pavement")
    marks=Part()
    for x in (-124,0,124):
        half=8 if x else 12
        for sign in (-1,1):
            for a,b in [(-350,-138),(-110,-14),(14,110),(138,350)]:
                mid=(a+b)/2
                marks.box(x+.16*sign,mid,.009,.115,b-a,.009,"Yellow")
                marks.box(x+(half-.38)*sign,mid,.009,.105,b-a,.009,"Line")
                for y in range(a,b-3,10):
                    marks.box(x+sign*(7.35 if not x else 4),y+1.55,.008,.12,3.1,.007,"Line")
                    marks.box(x+sign*.17,y+4,.019,.115,.1,.028,"Yellow")
                for offset in (-.86,.86):
                    center=5.5 if not x else 3.8
                    marks.box(x+(center+offset)*sign,mid,.003,.41,b-a,.004,"Wear")
            for y in (-124,0,124):
                marks.box(x+sign*half*.5,y+sign*13,.009,half-.6,.47,.008,"Line")
                for k in range(half//2):
                    marks.box(x+sign*(1+2*k),y+sign*10.55,.008,.82,2.85,.009,"Line")
                    marks.box(x-sign*(1+2*k),y+sign*10.55,.008,.82,2.85,.009,"Line")
                for k in range(-4,4):
                    marks.box(x+sign*(half+2.2),y+1+2*k,.009,2.6,.73,.008,"Line")
                marks.box(x+sign*(half+4.4),y-sign*4,.008,.46,7.55,.009,"Line")
                # Thermoplastic through arrows with tapered arrowheads.
                sy=y+sign*25
                for lane in ([5.5,9.6] if not x else [3.8]):
                    px=x+sign*lane
                    marks.box(px,sy,.012,.25,3.5,.007,"Line")
                    marks.tri((px-sign,sy-sign*1.72,.016),(px,sy-sign*3.75,.016),(px+sign,sy-sign*1.72,.016),"Line")
        for sign in (-1,1):
            for a,b in [(-350,-137),(-111,-17),(17,111),(137,350)]:
                marks.box((a+b)/2,x+sign*.16,.008,b-a,.115,.009,"Yellow")
                marks.box((a+b)/2,x+sign*7.6,.008,b-a,.12,.009,"Line")
                for j in range(a,b-3,10):
                    marks.box(j+1.5,x+sign*4,.009,3,.115,.008,"Line")
    for y in range(-186,200,32):
        for x in (-124,0,124):
            for s in (-1,1):
                px=x+s*(11.4 if not x else 7.4)
                marks.box(px,y,.009,.65,1.2,.012,"Steel")
                for i in range(8):
                    marks.box(px,y-.49+i*.14,.018,.55,.062,.008,"Black")
            marks.bar((x+2,y+4,0),(x+2,y+4,.017),.395,"Steel",18)
            marks.bar((x+2,y+4,.017),(x+2,y+4,.021),.345,"Shadow",18)
            for i in range(-3,4):
                marks.box(x+2+i*.075,y+4,.025,.019,.45,.009,"Steel",0)
    marks.save("TrafficPaint","none","Highway")
    place("TrafficPaint")
    # Quadrants: sidewalks and rounded curb returns. Leave broad curb cuts for
    # front drives and rear parking access. No ground plane above the traffic grid.
    g=Part()
    g.box(64,62,.04,103.94,107.94,.16,"Lot")
    for x,width in ((15.5,7),(113,6)):
        for y,d in ((23,30),(53,16),(84,32),(112,8)):
            g.box(x,y,.123,width,d,.013,"Walk")
        for y in (41.5,64.5,104):
            d=7 if y<100 else 8
            g.box(x,y,.124,width,d,.014,"Walk")
    for y in (11,113):
        g.box(64.5,y,.124,91,6,.015,"Walk")
    for x in (12.12,115.88):
        for y,d in ((24,28),(53,16),(84,32),(111,6)):
            g.box(x,y,.092,.24,d,.18,"Walk")
            for k in (-.11,.11):
                g.box(x+k,y,.134,.02,d,.056,"Ivory")
    for y in (8.12,115.88):
        for x,w in ((36,44),(91,46)):
            g.box(x,y,.092,w,.24,.18,"Walk")
    g.save("CasinoBlock",folder="Highway")
    # Rotation by 180° and mirrored Y for the two other lots.
    for sx in (-1,1):
        for sy in (-1,1):
            place("CasinoBlock",scale=(sx,sy,1))
    g=Part()
    for y in range(10,116,2):
        for x,w in ((15.5,6.98),(113,5.98)):
            g.box(x,y,.134,w,.026,.005,"Shadow")
    for x in (14.45,16.78,112,114):
        g.box(x,62,.134,.022,107.9,.005,"Shadow")
    for y in (11,113):
        for x in range(20,110,2):
            g.box(x,y,.136,.025,5.95,.006,"Shadow")
        g.box(64.5,y,.136,91,.029,.006,"Shadow")
    for y in (18,36,78,96):
        g.box(13.6,y,.139,.47,.8,.01,"Metal")
    for y in (16,33,80,94):
        g.box(17.8,y,.14,.65,.64,.013,"Tan")
    for x in (68,106):
        g.box(x,62,.13,.1,95,.006,"Line")
    g.save("WalkJoints","none","Highway",135)
    for sx in (-1,1):
        for sy in (-1,1):
            place("WalkJoints",scale=(sx,sy,1))
    # Parking modules, 90 degree stalls with a wheel stop and two-way aisle.
    rows=Part()
    for i in range(11):
        rows.box(0,i*3-15,.009,5.65,.1,.012,"Line")
        if i<10:
            rows.box(2.12,i*3-13.5,.077,.18,1.7,.145,"Walk")
            rows.box(2.12,i*3-13.5,.152,.18,1.27,.008,"Yellow")
    rows.save("ParkRow",folder="MotorCourts",cull=185)
    for sx in (-1,1):
        for sy in (-1,1):
            for x in (76,88,101):
                for y in (31,64,95):
                    if (sx,sy)==(-1,1) and y==95: continue
                    if x==101 and y==31 and sx==1 and sy==-1: continue
                    yaw=180 if x==76 else 0
                    place("ParkRow",sx*x,sy*y,.122,yaw if sx==1 else yaw+180)
                    for k in range(-9,10,2):
                        if rng.random()<.54:
                            place("Cruiser"+str(rng.randrange(5)),sx*(x+(.45 if x==76 else -.45)),sy*y+k*1.5,.14,
                                  yaw+(0 if sx==1 else 180)+rng.uniform(-3,3))
    # Curb and shale aprons around the nine intersections, beyond the core.
    for a in (-1,1):
        for b in (-1,1):
            g=Part()
            for x,y,w,d in ((64,233,104,202),(233,62,202,108),(233,233,202,202)):
                g.box(a*x,b*y,.035,w-.04,d-.04,.17,"Sand")
                g.box(a*(x-w*.5+2.25),b*y,.091,4.45,d-.08,.13,"Walk")
                g.box(a*x,b*(y-d*.5+2.25),.09,w-.08,4.46,.129,"Walk")
                if w==104:g.box(a*114,b*y,.09,3.92,d-.05,.145,"Walk")
                if d==108:g.box(a*x,b*114,.09,w-.05,3.96,.144,"Walk")
            name=f"Edge{a+1}{b+1}"
            g.save(name,folder="Highway")
            place(name)
