"""Full-size mid-seventies parking props. Metres, nose +X, up +Z."""

from math import cos, pi, sin


def car(g, paint, variant=0):
    """Build a four-door sedan (0) or vinyl-roof personal coupe (1)."""
    coupe = variant == 1
    bright, dark, tire = 'Chrome', 'Black', 'Rubber'
    steel, white, glass = 'Steel', 'Ivory', 'Glass'
    box = g.box

    def quad(a, b, c, d, mat, reverse=False):
        if reverse:
            g.quad(a, d, c, b, mat)
        else:
            g.quad(a, b, c, d, mat)

    def strips(p, r, mats, reverse=False):
        for i, mat in enumerate(mats):
            quad(p[i], r[i], r[i+1], p[i+1], mat, reverse)

    def mix(a, b, t):
        return a + (b-a)*t

    # The sill and arch returns close against the dark floor pan. The two
    # radii leave a narrow folded lip, separate from the actual tire.
    axles = (-1.54, 1.54)
    floor, belt, deck = .205, .785, .936
    end = 2.465
    box(0, 0, .352, 4.88, 1.38, .356, dark)

    def width(x):
        return .95 - max(0, abs(x)-2.04)*.094

    def top(x):
        return deck - max(0, abs(x)-1.52)*(.039 if x > 0 else .052)

    def wheel(x, s):
        # Cross-section from the hidden inner bead, over the tread, down
        # the whitewall and through the recessed dish of the wheel cover.
        profile = ((.715, .235), (.715, .307), (.742, .34),
                   (.887, .34), (.914, .316), (.925, .285),
                   (.926, .253), (.918, .221), (.923, .206),
                   (.902, .177), (.913, .147), (.935, .091),
                   (.937, .062), (.946, .054))
        bands = [tire]*5 + [white, tire, bright, steel, dark,
                             bright, steel, bright]

        def polar(y, radius, angle):
            return x + radius*cos(angle), s*y, .34 + radius*sin(angle)

        n = 20
        step = 2*pi/n
        rings = [[polar(y, r, i*step) for y, r in profile] for i in range(n)]
        for i, row in enumerate(rings):
            nxt = rings[(i+1) % n]
            strips(row, nxt, bands, s > 0)
            for k, mat, side in ((0, tire, -s), (-1, bright, s)):
                a, b = row[k], nxt[k]
                if side > 0:
                    a, b = b, a
                g.tri((x, a[1], .34), a, b, mat)
            # Narrow radial flutes on the convex cap.
            a = (i+.5)*step
            quad(polar(.932, .103, a-.047), polar(.918, .139, a-.078),
                 polar(.918, .139, a+.078), polar(.932, .103, a+.047),
                 steel, s > 0)

    def arch(x, s):
        def rim(r, y):
            return ([(x-r, s*y, floor)] +
                    [(x-r*cos(i*pi/12), s*y, .34+r*sin(i*pi/12))
                     for i in range(13)] + [(x+r, s*y, floor)])

        inner = rim(.38, .685)
        edge = rim(.38, .966)
        outer = rim(.403, .95)
        for i in range(len(edge)-1):
            j = i+1
            quad(edge[i], edge[j], inner[j], inner[i], dark, s < 0)
            quad(edge[i], edge[j], outer[j], outer[i], bright, s > 0)
            a, b = inner[i], inner[j]
            if s < 0:
                a, b = b, a
            g.tri((x, s*.685, .34), a, b, dark)
            if 0 < i < 13:
                a, b = outer[i], outer[j]
                quad(a, b, (b[0], b[1], belt), (a[0], a[1], belt),
                     paint, s > 0)
        wheel(x, s)

    # Shoulder, pronounced fender peaks, hood gutters and a low center crease.
    def crown(x, s):
        w, z = width(x), top(x)
        return [(x, s*y, h) for y, h in (
            (0, z+.011), (.17, z), (.717, z), (.723, z-.006),
            (.734, z-.006), (.746, z+.004), (w-.096, z+.016),
            (w-.041, z-.006), (w, .827), (w, belt))]

    def side_panel(s, x1, x2, z1, z2, offset, mat):
        a, b = s*(width(x1)+offset), s*(width(x2)+offset)
        quad((x1, a, z1), (x2, b, z1), (x2, b, z2), (x1, a, z2),
             mat, s > 0)

    # The cabin sits farther aft on the longer-hood two-door.
    rear, front = (-1.475, .755) if coupe else (-1.345, .965)
    back_top, front_top = (-.855, .166) if coupe else (-.947, .475)
    roof = 1.298 if coupe else 1.364
    roof_mat = white if coupe else paint
    posts = [-end, -2.04, -1.943, -1.52, rear, -1.137,
             front, 1.137, 1.52, 1.943, 2.04, end]
    for s in (-1, 1):
        for axle in axles:
            arch(axle, s)
        for x1, x2 in zip(posts, posts[1:]):
            gap = any(x1 >= x-.4031 and x2 <= x+.4031 for x in axles)
            if not gap:
                side_panel(s, x1, x2, floor, belt, 0, paint)
                side_panel(s, x1, x2, .237, .274, .003, bright)
                quad((x1, s*width(x1), floor), (x2, s*width(x2), floor),
                     (x2, s*.68, floor), (x1, s*.68, floor), dark, s < 0)
            strips(crown(x1, s), crown(x2, s),
                   [paint, paint, paint, dark if x2 <= rear or x1 >= front
                    else paint, paint, paint, paint, paint, paint], s < 0)
            side_panel(s, x1, x2, .758, .782, .003, bright)
            side_panel(s, x1, x2, .764, .776, .005, tire)

        # Wrap the stamped end panels around the hood and trunk contours.
        for e in (-1, 1):
            x = e*end
            section = crown(x, s)
            for a, b in zip(section, section[1:-1]):
                quad((x, a[1], belt), (x, b[1], belt), b, a,
                     paint, e != s)
            quad((x, 0, floor), (x, s*width(x), floor),
                 (x, s*width(x), belt), (x, 0, belt), paint, e != s)
            quad((x, 0, floor), (x, s*.68, floor), (e*2.43, s*.68, floor),
                 (e*2.43, 0, floor), dark, e == s)
            # Side marker bezels follow the taper at each end.
            u = e*2.271
            side_panel(s, u-.09, u+.09, .576, .652, .004, bright)
            side_panel(s, u-.078, u+.078, .588, .64, .006,
                       'Amber' if e > 0 else 'Tail')

        # Door outlines turn under the shoulder and round into the sill.
        door_back = -.713 if coupe else -1.068
        split = -.145
        jambs = [door_back, front-.045] if coupe else [door_back, split, front-.045]
        for j, x in enumerate(jambs):
            dx = .059 if j == 0 else (-.024 if j == len(jambs)-1 else 0)
            seam = [(x+dx, .954, .286), (x, .954, .377),
                    (x, .954, .827), (x, .912, .933), (x, .854, .955),
                    (x, .839, .954)]
            for a, b in zip(seam, seam[1:]):
                quad((a[0]-.005, s*a[1], a[2]), (a[0]+.005, s*a[1], a[2]),
                     (b[0]+.005, s*b[1], b[2]), (b[0]-.005, s*b[1], b[2]),
                     dark, s > 0)
        side_panel(s, door_back+.059, front-.069, .282, .29, .004, dark)
        for x in jambs[:-1]:
            box(x+.142, s*.958, .807, .156, .019, .03, bright)
            box(x+.142, s*.969, .804, .109, .005, .011, dark)
            box(x+.078, s*.956, .726, .021, .013, .021, bright)

    # Parametric greenhouse: the side lights, brightwork and pillars share
    # the same tumblehome. The end glass slopes to the cowl and parcel shelf.
    def side(s, x, t):
        return x, s*mix(.842, .673, t), mix(.94, roof, t)

    def pane(points, outside, inside, mat, reverse):
        # Inset by fractions of each edge, preserving the rake at the corners.
        def point(u, v):
            a, b, c, d = points
            return tuple(mix(mix(a[k], b[k], u), mix(d[k], c[k], u), v)
                         for k in range(3))

        prev = points
        for u, v, trim in (outside, inside):
            inset = [point(u, v), point(1-u, v), point(1-u, 1-v), point(u, 1-v)]
            for i in range(4):
                quad(prev[i-1], prev[i], inset[i], inset[i-1], trim, reverse)
            prev = inset
        quad(*prev, mat, reverse)

    for s in (-1, 1):
        # Quarter panel and sail pillar, sweeping farther forward on the coupe.
        daylight = -.995 if coupe else -1.16
        sail = -.53 if coupe else -.805
        quad(side(s, rear, 0), side(s, daylight, 0),
             side(s, sail, 1), side(s, back_top, 1), roof_mat, s > 0)
        pillar = -.322 if coupe else split
        for x0, x1, t0, t1 in [(daylight, pillar, sail, pillar),
                               (pillar, front, pillar, front_top)]:
            points = [side(s, x0, 0), side(s, x1, 0),
                      side(s, t1, 1), side(s, t0, 1)]
            pane(points, (.031, .075, roof_mat), (.048, .109, bright),
                 glass, s > 0)
        box((rear+front)/2, s*.843, .955, front-rear, .018, .023, bright)
        # Stalk and rectangular rear-facing mirror.
        mx = front-.254
        box(mx, s*.867, 1.003, .057, .174, .032, bright)
        box(mx, s*.935, 1.047, .082, .100, .088, bright)
        box(mx-.043, s*.935, 1.047, .008, .086, .069, dark)
        box(mx-.049, s*.935, 1.047, .006, .078, .058, steel)

    def shut_line(u, s):
        return [(u, s*y, deck+rise) for y, rise in
                ((0, .014), (.17, .003), (.721, .003))]

    for e, x, xt in [(-1, rear, back_top), (1, front, front_top)]:
        points = [side(-1, x, 0), side(1, x, 0),
                  side(1, xt, 1), side(-1, xt, 1)]
        pane(points, (.041, .052, paint if e > 0 else roof_mat),
             (.055, .083, bright), glass, e < 0)
        # Close the gap under the glass against the crowned sheet metal.
        quad((x, -.842, .914), (x, .842, .914), points[1], points[0],
             tire, e < 0)
        # Transverse hood and deck-lid shut lines conform to the center rib.
        for s in (-1, 1):
            u = x + e*(.128 if e > 0 else .03)
            strips(shut_line(u, s), shut_line(u+.009, s), [dark, dark], s < 0)

    # Slotted cowl and two swept blades held above the sloped glass.
    def blade(t, y, depth=.008):
        return mix(front, front_top, t)+depth, y, mix(.94, roof, t)

    for s in (-1, 1):
        for i in range(12):
            y = s*(.212+.039*i)
            quad((front+.026, y-.009, .939), (front+.102, y-.009, .939),
                 (front+.102, y+.009, .939), (front+.026, y+.009, .939), dark)
        start = .36*s-.305
        quad(blade(.105, start), blade(.152, start+.61),
             blade(.175, start+.61), blade(.128, start), tire)
        quad(blade(.037, start+.053, .012), blade(.037, start+.089, .012),
             blade(.14, start+.327, .012), blade(.14, start+.291, .012), steel)

    # Shallow double crown, rolled edges and rain gutters.
    def roof_section(x, inset, lift):
        return [(x, y*(.673-inset)/.673, roof+rise+lift)
                for y, rise in ((-.673, 0), (-.633, .019), (-.53, .031),
                                (0, .047), (.53, .031), (.633, .019), (.673, 0))]

    r0 = [(back_top, y, roof) for _, y, _ in roof_section(back_top, 0, 0)]
    r1 = roof_section(back_top+.067, .021, .026)
    r2 = roof_section(front_top-.07, .021, .026)
    r3 = [(front_top, y, roof) for _, y, _ in roof_section(front_top, 0, 0)]
    for a, b in ((r0, r1), (r1, r2), (r2, r3)):
        strips(a, b, [roof_mat]*6)
    for s, i in ((-1, 0), (1, -1)):
        quad(r0[i], r3[i], r2[i], r1[i], roof_mat, s > 0)
        box((back_top+front_top)/2, s*.675, roof, front_top-back_top,
            .016, .016, bright)

    # Impact bumpers with a black insert and two projecting overriders.
    # Layered fascia details only need an outward face on the metal backing.
    def fascia(e, x, y, z, w, h, mat):
        l, r = y-w/2, y+w/2
        b, t = z-h/2, z+h/2
        quad((e*x, l, b), (e*x, r, b), (e*x, r, t), (e*x, l, t), mat, e < 0)

    for e in (-1, 1):
        box(e*2.508, 0, .416, .136, 1.90, .175, bright)
        box(e*2.579, 0, .418, .014, 1.904, .052, tire)
        box(e*2.486, 0, .286, .056, 1.68, .08, paint)
        for s in (-1, 1):
            box(e*2.407, s*.942, .416, .276, .046, .17, bright)
            box(e*2.407, s*.967, .418, .277, .009, .052, tire)
            box(e*2.575, s*.407, .425, .044, .078, .218, bright)
            fascia(e, 2.6, s*.407, .425, .058, .189, tire)
        box(e*2.58, 0, .403, .029, .339, .178, dark)
        fascia(e, 2.596, 0, .403, .313, .151, white)
        fascia(e, 2.597, 0, .458, .28, .016, steel)
        for k in (-3, -2, -1, 1, 2, 3):
            fascia(e, 2.598, .037*k, .394, .018, .064, steel)

    # Split egg-crate radiator grille; the coupe gets horizontal bars and
    # stacked rectangular lamps, the sedan paired lamps side by side.
    grille = .573 if coupe else .431
    box(2.49, 0, .687, .079, grille*2, .344, bright)
    fascia(1, 2.531, 0, .687, grille*2-.043, .305, dark)
    for i in range(-13, 14):
        fascia(1, 2.533, (grille-.043)*i/13, .687,
               .008 if coupe else .013, .302, steel if coupe else bright)
    for i in range(-4, 5):
        fascia(1, 2.535, 0, .687+.033*i, grille*2-.043,
               .011 if coupe else .006, bright)
    box(2.533, 0, .687, .025, .036, .343, bright)
    box(-2.477, 0, .661, .043, 1.791, .279, bright)
    fascia(-1, 2.501, 0, .661, 1.758, .241, paint if coupe else dark)
    for s in (-1, 1):
        yc = s*(.903+grille)/2
        span = .891-grille
        box(2.481, yc, .673, .059, span, .303, bright)
        fascia(1, 2.512, yc, .673, span-.024, .276, dark)
        for i in (-1, 1):
            y = yc if coupe else yc+.103*i
            z = .672+.067*i if coupe else .709
            w, h = (.201, .121) if coupe else (.191, .154)
            fascia(1, 2.514, y, z, w, h, bright)
            fascia(1, 2.516, y, z, w-.023, h-.023, 'Headlamp')
            fascia(1, 2.518, y, z-.028, w-.025, .007, white)
        if coupe:
            fascia(1, 2.514, s*.855, .674, .047, .246, 'Amber')
        else:
            fascia(1, 2.514, yc, .574, .367, .05, 'Amber')

        y = s*(.735 if coupe else .564)
        w = .253 if coupe else .587
        fascia(-1, 2.503, y, .661, w, .211, bright)
        fascia(-1, 2.505, y, .661, w-.02, .19, 'Tail')
        for i in (-1, 1):
            if coupe:
                fascia(-1, 2.507, y, .661+i*.031, w-.02, .009, bright)
            else:
                fascia(-1, 2.507, y+i*.094, .661, .015, .19, bright)
        fascia(-1, 2.504, y-s*(w/2+.051), .661, .069, .14, white)
        box(-2.406, s*.677, .208, .23, .091, .061, steel)
        fascia(-1, 2.523, s*.677, .208, .078, .048, dark)
