"""Draw the Strip '76 paired RGB sign atlases. Run with Blender's Python -B."""
from pathlib import Path
import sys
from math import pi, cos, sin, hypot
from random import Random

OUT = Path(__file__).resolve().parents[2] / "MyProject/Saved/Strip76"
sys.path.insert(0, str(OUT / "lib"))
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 2048, 1024
ink, ivory, gold, red, aqua = "170f22", "fff0bd", "ffb635", "f33b28", "36e8de"
rng = Random(76)


def rgb(s):
    return ImageColor.getrgb("#"+s) if s else (0, 0, 0)


def paint(method, data, c, lit=None, **opt):
    for tool, color in ((d, c), (e, lit)):
        getattr(tool, method)(data, fill=rgb(color), **opt)


def poly(p, c, l=None):
    paint("polygon", p, c, l)


def line(p, w, c, l=None):
    paint("line", p, c, l, width=w, joint="curve")


def oval(x, y, a, b, c, l=None):
    paint("ellipse", (x-a, y-b, x+a, y+b), c, l)


def box(x, y, u, v, r, c, l=None):
    paint("rounded_rectangle", (x, y, u, v), c, l, radius=r)


def ring(x, y, a, b, w, c, l=None, start=0, end=360):
    paint("arc", (x-a, y-b, x+a, y+b), c, l, width=w, start=start, end=end)


def curve(p):
    """Chain of cubic segments, sharing endpoints."""
    pts = []
    for k in range(0, len(p)-3, 3):
        for j in range(41):
            t = j/40
            s = 1-t
            weights = (s**3, 3*s*s*t, 3*t*t*s, t**3)
            pts.append(tuple(sum(v[i]*a for v, a in zip(p[k:], weights)) for i in (0, 1)))
    return pts


def tube(p, w, c, l):
    line(p, w+12, ink)
    line(p, w+5, c, c)
    line(p, w, ivory, l)


def star(x, y, a, b, c, l=None, n=4, inner=.18, turn=0):
    poly([(x+a*cos(pi*i/n+turn)*(inner if i % 2 else 1),
           y+b*sin(pi*i/n+turn)*(inner if i % 2 else 1)) for i in range(n*2)], c, l)


def glint(x, y, s):
    star(x, y, s*.53, s*.6, gold, "d85f18", turn=.785)
    star(x, y, s*.76, s, ivory, "fff6ce")


def sparkles(bounds, amount):
    x, y, u, v = bounds
    for i in range(amount):
        a, b = rng.randint(x, u), rng.randint(y, v)
        if i % 5:
            r = rng.randint(2, 6)
            oval(a, b, r, r, ivory, "fdab76")
        else:
            glint(a, b, rng.randint(14, 43))


def bulb(x, y, r=10):
    oval(x, y+3, r+5, r+5, "321723")
    oval(x, y, r+2, r+2, "b66b30", "9e3810")
    oval(x, y, r, r, "ffe386", "ffbd4d")
    oval(x-1, y-2, r*.7, r*.7, "fffee5", "fff3c1")


def chase(a, b, pitch=45, r=10):
    dx, dy = b[0]-a[0], b[1]-a[1]
    count = max(1, round(hypot(dx, dy)/pitch))
    for i in range(count+1):
        bulb(a[0]+dx*i/count, a[1]+dy*i/count, r)


def letter(text, rect, font, c, l=None, edge=None, tilt=0, shadow=0, angle=0):
    """Fit by visible ink, preserving alignment between the enamel and tube passes."""
    x, y, u, v = rect
    w, h = u-x, v-y
    f = ImageFont.truetype(font+".ttf", 340)
    a, b, m, n = f.getbbox(text)
    src = Image.new("L", (m-a+96, n-b+96))
    dr = ImageDraw.Draw(src)
    dr.text((48-a, 48-b), text, fill=255, font=f)
    a, b, m, n = src.getbbox()
    scale = h/(n-b)
    pad = 60
    ww = w-abs(tilt)

    def mask(stroke):
        if stroke:
            dr.text((48-f.getbbox(text)[0], 48-f.getbbox(text)[1]), text,
                    font=f, fill=255, stroke_width=round(stroke/scale), stroke_fill=255)
        im = src.transform((w+2*pad, h+2*pad), Image.Transform.AFFINE,
                           ((m-a)/ww, tilt*(m-a)/(ww*h),
                            a-(pad+max(0, tilt)+tilt*pad/h)*(m-a)/ww,
                            0, 1/scale, b-pad/scale), Image.Resampling.BILINEAR)
        return im.rotate(angle, Image.Resampling.BILINEAR, expand=True) if angle else im

    inside = mask(0)
    left, top = (x+u-inside.width)//2, (y+v-inside.height)//2

    def stamp(mat, face, glow, offset=0):
        area = (left+offset//2, top+offset, left+offset//2+mat.width, top+offset+mat.height)
        D.paste(rgb(face), area, mat)
        E.paste(rgb(glow), area, mat)

    outside = mask(edge[0]) if edge else inside
    if shadow:
        stamp(outside, "200f25", None, shadow)
        stamp(outside, "78252e", None, shadow//2)
    if edge:
        stamp(outside, *edge[1:])
    stamp(inside, c, l)


def begin(top, bottom):
    global D, E, d, e
    D = Image.fromarray(np.linspace(rgb(top), rgb(bottom), H).astype("uint8")[:, None, :]).resize((W, H))
    E = Image.new("RGB", (W, H))
    d, e = ImageDraw.Draw(D), ImageDraw.Draw(E)


def frame(c, l, bulbs=True, radius=74):
    for inset, width, color, glow in [(0, 36, "150f1a", None), (6, 6, "956449", None),
                                      (13, 46, "4b2431", None), (14, 5, gold, "81350d"),
                                      (52, 13, ink, None), (54, 8, c, l), (68, 3, c, l)]:
        for tool, col in ((d, color), (e, glow)):
            tool.rounded_rectangle((inset, inset, W-inset-1, H-inset-1),
                                   radius=max(1, radius-inset), outline=rgb(col), width=width)
    for y in [35, H-36]:
        if bulbs:
            chase((radius, y), (W-radius, y), 48)
        else:
            line([(radius, y), (W-radius, y)], 8, c, l)
    for x in [35, W-36]:
        if bulbs:
            chase((x, radius), (x, H-radius), 48)
        else:
            line([(x, radius), (x, H-radius)], 8, c, l)


def comet():
    begin("063c47", "130d24")
    sparkles((82, 78, 1950, 936), 142)
    for i, color in enumerate(["761a27", "ff4421", "ffa21c", "ffdf71"]):
        poly([(55, 810+i*38), (473, 236+i*63), (595, 412+i*46), (55, 960)],
             color, [None, "c72209", "f8660b", "ffb926"][i])
    for a in (0, .93):
        orbit = [(411+344*cos(t/90)*cos(a)-119*sin(t/90)*sin(a),
                  418+344*cos(t/90)*sin(a)+119*sin(t/90)*cos(a)) for t in range(567)]
        line(orbit, 12, "24b6b0", "0e8a98")
    oval(412, 413, 166, 166, red, "ba1e08")
    ring(412, 413, 149, 149, 9, gold, "ff9b31")
    star(412, 413, 283, 277, gold, "ff7314", 8, .24, .3927)
    star(412, 413, 322, 350, ivory, "ffe8a1", 4, .19)
    oval(412, 413, 57, 57, gold, "ffb941")
    glint(412, 413, 94)
    glint(187, 200, 54)
    letter("COPPER", (739, 117, 1934, 390), "impact", "ffbc41", "ff771d", (9, ivory, "ffdb67"), 67, 23)
    letter("COMET", (589, 444, 1885, 763), "impact", "ff4627", "ef260c", (12, "ffca60", "ffae31"), 78, 24)
    poly([(405, 824), (1928, 799), (1840, 932), (255, 932)], "09717a", "043d4f")
    letter("H O T E L   &   C A S I N O", (565, 841, 1749, 911), "ariblk", ivory, "90ffff", tilt=19)
    frame(aqua, "21ccd5", radius=103)


def butterfly():
    begin("190e34", "581040")
    for i in range(-10, 11):
        poly([(1024, 655), (1024+i*135, 0), (1024+i*135+56, 0)], "41154b")
    sparkles((77, 85, 1964, 906), 163)
    for s in [-1, 1]:
        def path(points):
            return curve([(1024+s*x, y) for x, y in points])
        for pts, col, glow in [
            ([(0, 303), (92, 90), (500, 34), (420, 182), (370, 292), (268, 297), (0, 324)], "ff60ae", "ef2787"),
            ([(23, 315), (304, 212), (373, 353), (226, 385), (148, 398), (70, 352), (23, 315)], "ad4cda", "9e1c9e")]:
            poly(path(pts), col, glow)
            line(path(pts), 9, "ffc6e3", "ff92ce")
        for i in range(3):
            y = 114+i*48
            x = 368-i*42
            poly(path([(37, 303), (80, 239), (x-64, y-10), (x, y),
                       (x+20, y+32), (140, 271), (37, 303)]), "53164e")
            oval(1024+s*x, y+13, 12, 12, ivory, "ffdca7")
        poly(path([(42, 320), (212, 268), (277, 316), (229, 343),
                   (196, 363), (129, 354), (42, 320)]), "551959")
        for i in range(5):
            oval(1024+s*(118+i*26), 322+i*3, 5+i, 5+i, "ffd8df", "ff94d2")
        tube(path([(10, 270), (6, 163), (154, 137), (101, 193)]), 5, "ed398f", "ff9acd")
        tube(path([(313, 340), (575, 417), (706, 120), (868, 226),
                   (946, 280), (836, 353), (811, 280)]), 6, "ff458b", "ff93c7")
        glint(1024+s*633, 290, 79)
        for y in [822, 846, 870]:
            line([(1024+s*578, y), (1024+s*(849-abs(y-846)*2), y)], 7, "ff79b8", "f42a73")
    oval(1024, 301, 16, 82, ivory, "ffce8c")
    letter("MARIPOSA", (113, 428, 1935, 716), "georgiab", "ffe7c8", "ffb589",
           (10, "ec327e", "ea1572"), shadow=24)
    letter("H O T E L   &   C A S I N O", (487, 804, 1561, 888), "segoeuib", "ffaad1", "ff71bd")
    frame("ff82cd", "ed2c9c")


def cardinal():
    begin("390b19", "8b171f")
    for x in [0, W]:
        for r in range(170, 1200, 112):
            ring(x, 0, r, r, 7, "74202b")
    for r in [348, 324, 302]:
        ring(1024, 431, r, r, 9, gold, "ae5910", 180, 360)
    for s in [-1, 1]:
        for i in range(9):
            x = 1024+s*(377+i*58)
            y = 368-(i-3)**2*7
            poly([(x, y-7), (x-s*40, y-80), (x+s*9, y-54),
                  (x+s*19, y-20)], "e48c24", "9a3c10")
            bulb(x, y+8, 9)
        x = 1024+s*752
        for r, c, l in [(115, gold, "ff8624"), (96, "93181e", None), (74, ivory, "ffbc53")]:
            star(x, 249, r, r, c, l, 8, .68)
        oval(x, 249, 32, 32, red, "e5270c")
    # Cardinal crest, scarlet plume, black bib and two-tone bill
    bird = [(824, 393), (895, 241), (873, 153), (989, 193), (953, 125), (1116, 190),
            (1171, 249), (1153, 327), (1098, 393)]
    poly(bird, "ff4027", "ce180b")
    line(bird, 10, "ffcf62", "ff9d24")
    poly([(869, 377), (975, 231), (930, 377)], "ac0e20")
    poly([(1008, 242), (1114, 215), (1162, 274), (1096, 371), (1046, 314)], ink)
    poly([(1149, 250), (1239, 298), (1120, 313)], gold, "ff8b17")
    oval(1091, 261, 17, 17, ivory, "ffc98b")
    oval(1094, 263, 9, 9, ink)
    box(75, 411, 1973, 744, 38, "440e16")
    letter("EL CARDENAL", (112, 445, 1936, 699), "timesbd", "ffbe42", "f48a1c", (7, ivory, "ffdc78"), shadow=20)
    for y in [748, 920]:
        line([(153, y), (1895, y)], 6, gold, "cb641a")
    letter("HOTEL   &   CASINO", (439, 784, 1609, 887), "georgiab", ivory, "ffbf72")
    for x in [251, 1797]:
        star(x, 836, 118, 65, gold, "f68a1b", 4, .31)
        oval(x, 836, 17, 17, ivory, "ffda7d")
    frame(gold, "ff8a25", radius=50)


def mesa():
    begin("102554", "051423")
    sparkles((78, 83, 1966, 418), 72)
    for i in range(11):
        y = 98+i*27
        dx = int((298**2-(y-377)**2)**.5)
        box(1024-dx, y, 1024+dx, y+22, 4, ["ffe46a", gold, "ff803c", "ff5042"][min(3, i//3)],
            ["ffcb43", "ff9130", "ee4815", "eb2520"][min(3, i//3)])
    for s in [-1, 1]:
        points = [(0, 398), (152, 302), (209, 298), (243, 198), (463, 198), (491, 263),
                  (534, 277), (562, 336), (640, 336), (672, 266), (747, 266), (792, 340), (970, 397)]
        path = [(1024+x*s, y) for x, y in points]
        poly(path, "095574", "032035")
        tube(path, 6, "08c8d1", "6bfaff")
        for i in range(4):
            x = 1024+s*(246+i*43)
            line([(x, 218), (x-s*53, 368)], 17, "1199b5", "066580")
        glint(1024+s*695, 166, 67)
    for y in [404, 750]:
        line([(97, y), (1951, y)], 8, "08bec5", "0097ba")
    letter("BLUE MESA", (123, 451, 1925, 695), "ariblk", "1ee1df", "09aabb", (9, "aeffff", "72eeff"), shadow=22)
    letter("H O T E L   &   C A S I N O", (452, 804, 1596, 887), "bahnschrift", ivory, "ffe39a")
    for x in [260, 1788]:
        for r, c, l in [(135, aqua, "0fb9cb"), (108, "063241", None), (77, gold, "ff7728")]:
            poly([(x-r, 848), (x, 848-r*.55), (x+r, 848), (x, 848+r*.55)], c, l)
    frame(aqua, "1bbdce", False, 46)


def revue():
    begin("1f0b2c", "9e1753")
    for i in range(12):
        poly([(388, 873), (i*215-600, 0), (i*215-521, 0)], "561341")
    oval(414, 504, 325, 367, "ff9c74", "702136")
    # Fan of individually ribbed ostrich feathers
    for i in range(13):
        a = -1.28+i*.13
        length = 410+88*cos(i*.91)
        def local(u, v):
            return (408+u*cos(a)+v*sin(a), 517+u*sin(a)-v*cos(a))
        p = [local(0, 0), local(-105, .76*length), local(-55, length), local(0, length),
             local(76, .92*length), local(64, .60*length), local(0, 0)]
        poly(curve(p), ["b50e52", "e52065", "ff5288"][i%3], "71103a")
        for j in range(12):
            v = length*(.34+j*.046)
            line([local(-38, v+24), local(0, v), local(31, v+21)], 4, "fa80a2", "b8265b")
        line([local(0, 0), local(0, length)], 5, gold, "ec6950")
    # Silhouette in profile, chignon, long gloves and a beaded stage gown
    oval(363, 362, 88, 91, ink)
    oval(459, 371, 100, 95, ink)
    poly([(468, 346), (550, 343), (558, 394), (583, 423), (559, 429),
          (547, 471), (501, 465), (493, 509), (581, 555), (616, 637),
          (570, 722), (675, 990), (199, 990), (354, 707), (294, 539),
          (409, 506), (425, 424)], ink)
    poly(curve([(353, 523), (132, 536), (182, 736), (202, 871),
                (191, 919), (166, 920), (218, 932), (267, 922), (211, 667), (377, 609)]), ink)
    poly([(566, 548), (641, 692), (722, 467), (692, 395), (731, 418), (743, 355),
          (757, 428), (759, 479), (702, 771), (632, 811), (542, 689)], ink)
    for i in range(4):
        line([(704, 484+i*10), (758, 503+i*10)], 6, gold, "e3943d")
    poly([(319, 610), (460, 700), (605, 600), (574, 728), (681, 960), (198, 960), (358, 723)], "e62b60", "751137")
    for i in range(11):
        line([(340+i*23, 948), (458, 708)], 5, "ffb633", "cc4e19")
    for j in range(3):
        ring(450, 485, 74+j*11, 55+j*14, 7, gold, "ffbb58", 10, 166)
    line([(366, 315), (476, 297), (549, 346)], 13, gold, "ffb557")
    oval(453, 412, 10, 32, ivory, "ffbb55")
    for p in [(449, 432, 46), (372, 313, 51), (458, 704, 53), (728, 505, 33)]:
        glint(*p)
    sparkles((82, 78, 1960, 915), 97)
    letter("Mariposa", (924, 104, 1547, 252), "segoescb", "ff91be", "ff468d", angle=5)
    line(curve([(1090, 268), (1200, 255), (1490, 229), (1559, 248)]), 7, "ffc1dd", "ff6aa2")
    letter("PRESENTS", (1603, 159, 1907, 204), "segoeuib", ivory, "ffbf8b")
    letter("JUNE", (897, 283, 1820, 467), "georgiab", ivory, "ffd198", shadow=17)
    letter("STARLING", (807, 500, 1925, 693), "impact", "ffc85b", "ff9e43", (6, ivory, "ffeab2"), shadow=16)
    letter("Starlight Revue", (934, 727, 1841, 829), "segoescb", "ffacc7", "ff6baf", angle=3)
    letter("NIGHTLY    •    8:00   &   11:30", (888, 874, 1898, 926), "ariblk", ivory, "ffc489")
    frame(gold, "e3802b")


def breakfast():
    begin("ffedbb", "eeb567")
    star(1600, 500, 830, 770, "f6cf8b", n=12, inner=.28)
    for a, b, c in [(471, 385, "57252a"), (459, 373, "128488"), (434, 347, "fffae0"),
                    (397, 310, "bbd5be"), (376, 294, "fff1be")]:
        oval(1534, 485, a, b, c)
    steak = curve([(1234, 416), (1136, 240), (1399, 147), (1603, 240),
                   (1779, 295), (1813, 568), (1561, 567), (1392, 575), (1320, 529), (1234, 416)])
    poly(steak, "913320")
    line(steak, 22, "562126")
    line(steak[:69], 12, "f68839")
    for j in range(6):
        x = 1280+53*j
        line([(x, 291+abs(j-2)*16), (x+97, 445+j*10)], 16, "571e20")
    for x, y in [(1732, 522), (1505, 639)]:
        for dx, dy, size in [(0, 0, 149), (-79, -15, 86), (57, 42, 103)]:
            oval(x+dx, y+dy, size, size*.83, "fffdf1")
        oval(x, y, 75, 68, "f57517")
        oval(x, y-10, 69, 56, "ffc31d", "965016")
        oval(x-24, y-33, 21, 12, ivory, "ffbd5a")
    for i in range(9):
        star(1748+rng.randrange(121), 287+rng.randrange(96), 35, 44, ["19744c", "619445"][i%2], n=6, inner=.52)
    letter("All Night", (162, 121, 889, 273), "segoescb", "176466", "0b8185", angle=5)
    line(curve([(321, 302), (619, 266), (964, 321), (913, 237)]), 10, "176466", "0b8185")
    letter("STEAK", (135, 331, 954, 552), "impact", "c72b21", "c02711", (7, "651b22", None), tilt=32)
    letter("& EGGS", (118, 587, 919, 780), "impact", "c72b21", "c02711", (6, "651b22", None), tilt=29)
    box(95, 813, 1929, 935, 27, "126365")
    letter("SERVED WITH TOAST", (158, 843, 941, 903), "ariblk", ivory, "ffbd78")
    letter("24 HOURS", (1543, 843, 1879, 903), "ariblk", ivory, "ffbd78")
    star(1237, 715, 293, 242, "822029", n=23, inner=.87)
    star(1237, 715, 278, 228, "f53c1c", "a81a09", 23, .87)
    letter("$1", (1048, 619, 1210, 813), "ariblk", ivory, "ffdd94")
    oval(1243, 793, 17, 17, ivory, "ffdd94")
    letter("49", (1271, 623, 1425, 751), "ariblk", ivory, "ffdd94")
    line([(1271, 779), (1425, 779)], 15, ivory, "ffdc88")
    frame(gold, "ff8c26", radius=59)


def pizza():
    begin("991218", "440d18")
    for i in range(20):
        x = 65+i*96
        for y in (79, 849):
            for j in range(2):
                box(x+48*j, y+48*j, x+48*j+47, y+48*j+47, 0, "ffeac5")
    box(84, 185, 1964, 838, 39, "80141e")
    letter("Lucky Slice", (141, 215, 1243, 433), "segoescb", "ffedac", "ffae54", (6, "581522", None), shadow=17, angle=5)
    tube(curve([(156, 508), (345, 466), (887, 426), (1177, 464)]), 11, "13bb72", "6ffe9b")
    letter("PIZZA", (150, 533, 1157, 791), "ariblk", "ffcb4f", "ff8b26", (9, ivory, "ffdeb2"), shadow=19)
    oval(1598, 510, 351, 348, "154f40")
    ring(1598, 510, 340, 337, 12, "70ef91", "1bef75")
    for x, y in [(1394, 412), (1771, 704), (1267, 692), (1853, 349)]:
        glint(x, y, 42)
    crust = curve([(1337, 291), (1480, 177), (1806, 245), (1883, 425)])
    p = crust+[(1418, 818), crust[0]]
    poly(p, "ffb732", "793519")
    line(p, 14, "5d1c17")
    for x, y, h in [(1464, 747, 85), (1548, 674, 114), (1692, 558, 69)]:
        box(x-17, y-55, x+17, y+h, 16, "ffb732", "793519")
    for x, y, r in [(1451, 393, 55), (1631, 434, 61), (1766, 437, 43), (1521, 587, 54)]:
        oval(x, y, r, r, "8a1919")
        oval(x, y-6, r-4, r-6, "ed3021", "a31909")
        for j in range(6):
            oval(x+rng.randint(-25, 25), y+rng.randint(-25, 25), 5, 5, "ff8050")
    for x, y in [(1449, 504), (1615, 550), (1542, 345), (1462, 673)]:
        ring(x, y, 27, 26, 13, "311a20")
    line(crust, 87, "8c361c")
    line(crust, 62, "f48526", "501a06")
    line([(x, y-18) for x, y in crust], 9, "ffd85a", "b04813")
    frame("63ee88", "23d879", False, 61)


def sundial():
    begin("064451", "0f2632")
    sparkles((80, 89, 1960, 924), 129)
    for i, c in enumerate(["e44d26", "fd872e", "ffc149"]):
        poly([(65, 375+i*52), (1980, 123+i*43), (1980, 162+i*43), (65, 425+i*52)], c, "852812")
    for r, col, glow in [(305, ink, None), (287, "ff572b", "e33e0e"), (259, "ffbe3a", "e07310"), (222, "fff4bd", "ffb75b")]:
        star(408, 381, r, r, col, glow, 16, .66)
    oval(408, 381, 149, 149, "203542")
    ring(408, 381, 144, 144, 7, aqua, "21bcc8")
    for i in range(12):
        bulb(408+119*cos(i*pi/6), 381+119*sin(i*pi/6), 8)
    poly([(333, 517), (392, 367), (502, 177), (424, 393)], "ff5229", "ff3412")
    glint(408, 381, 53)
    letter("Sundial", (679, 190, 1875, 531), "segoescb", "fff2b5", "ffcf79", (12, "2e1924", None), 27, 21, 6)
    tube(curve([(662, 596), (765, 488), (1591, 597), (1887, 450),
                (1968, 402), (1926, 523), (1818, 524)]), 10, "fa522b", "ff8149")
    for j, ch in enumerate("MOTORLODGE"):
        x = 157+j*168+(62 if j >= 5 else 0)
        y = 628-(j % 2)*17
        box(x, y, x+149, y+167, 13, "062532")
        box(x, y, x+142, y+160, 13, aqua, "0d777d")
        letter(ch, (x+24, y+26, x+118, y+133), "ariblk", "112231")
    poly([(254, 846), (1617, 846), (1617, 806), (1860, 881), (1617, 951),
          (1617, 920), (254, 920)], "ee4426", "a2180b")
    letter("V A C A N C Y", (672, 855, 1363, 912), "ariblk", ivory, "ffdc98")
    chase((317, 883), (597, 883), 40, 8)
    chase((1433, 883), (1738, 883), 40, 8)
    frame(aqua, "15bac7", False, 106)


def finish(index):
    # Local bloom and warm painted patina; emission stays black between fixtures.
    small = E.resize((512, 256), Image.Resampling.BILINEAR)
    glow = small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.Resampling.BILINEAR)
    face = ImageChops.screen(D, glow.point(lambda n: n*.39))
    noise = np.random.default_rng(1976+index).normal(0, 3.4, (H, W)).astype(np.int16)
    face = Image.fromarray(np.clip(np.asarray(face)+noise[:, :, None], 0, 255).astype(np.uint8))
    return face, E


if __name__ == "__main__":
    from PIL.PngImagePlugin import PngInfo
    meta = PngInfo()
    meta.add(b"sRGB", b"\0")
    OUT.mkdir(parents=True, exist_ok=True)
    pages = [Image.new("RGB", (W*2, H*4)) for _ in range(2)]
    for i, draw in enumerate((comet, butterfly, cardinal, mesa, revue, breakfast, pizza, sundial)):
        draw()
        for page, panel in zip(pages, finish(i)):
            page.paste(panel, (i % 2*W, i//2*H))
    for page, kind in zip(pages, "DE"):
        page.save(OUT/f"T_Signs_{kind}.png", pnginfo=meta, compress_level=3)
