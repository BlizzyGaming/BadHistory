"""Seeded, metre-scale Strip vegetation. Only the supplied triangle sink is mutated."""

from math import cos, sin, pi, sqrt, tau
from random import Random


_UP = (0., 0., 1.)
_GOLDEN = pi * (3. - sqrt(5.))


def _move(p, v, d):
    return (p[0] + d*v[0], p[1] + d*v[1], p[2] + d*v[2])


def _mix(a, b, t):
    return tuple(x + (y-x)*t for x, y in zip(a, b))


def _unit(v):
    length = sqrt(sum(x*x for x in v))
    return tuple(x/length for x in v)


def _cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y*w-z*v, z*u-x*w, x*v-y*u)


def _radial(a, elevation=0.):
    return (cos(a)*cos(elevation), sin(a)*cos(elevation), sin(elevation))


def _ring(p, r, n, phase=0., u=(1., 0., 0.), v=(0., 1., 0.), groove=1.):
    points = []
    for i in range(n):
        a = phase + i*tau/n
        radius = r * (groove if i % 2 else 1.)
        points.append(_move(_move(p, u, radius*cos(a)), v, radius*sin(a)))
    return points


def _join(g, lower, upper, mat):
    for i in range(len(lower)):
        g.quad(lower[i-1], lower[i], upper[i], upper[i-1], mat)


def _cap(g, ring, tip, mat):
    for i in range(len(ring)):
        g.tri(ring[i-1], ring[i], tip, mat)


def _trunk(g, foot, h, fan, rng):
    # Staggered courses share their corners. Each retained petiole base is a
    # raised, upward-pointing diamond; older Washingtonia bark sheds the boots.
    n = 10
    courses = min(41, round(h/.215))
    radius = rng.uniform(.185, .235) if fan else rng.uniform(.31, .38)
    lean = _radial(rng.random()*tau)
    drift = h*rng.uniform(.008, .055)
    bow = h*rng.uniform(-.026, .026)

    def center(t):
        return _move(_move(foot, _UP, h*t), lean, drift*t + bow*sin(pi*t))

    rings = []
    for k in range(courses+1):
        t = k/courses
        flare = .5*max(0., 1.-t*h/.9)**2 + .28*max(0., 1.-(1.-t)*h/1.4)
        r = radius*(1.06-.13*t + flare + .025*sin(11.*t))
        rings.append(_ring(center(t), r, n, pi*k/n))

    for i in range(n):
        g.tri(rings[0][i-1], rings[0][i], rings[1][i-1], 'Bark')
        g.tri(rings[-2][i], rings[-1][i], rings[-1][i-1], 'Bark')
    _cap(g, rings[0][::-1], foot, 'Bark')
    for k in range(1, courses):
        for i in range(n):
            low, high = rings[k-1][i], rings[k+1][i-1]
            left, right = rings[k][i-1], rings[k][i]
            if fan and k < courses*.77:
                g.tri(low, right, high, 'Bark')
                g.tri(high, left, low, 'Bark')
                continue
            a = (2*i+k-1)*pi/n
            lip = _move(_mix(low, high, rng.uniform(.54, .69)),
                        _radial(a), radius*rng.uniform(.09, .19))
            g.tri(low, right, lip, 'Bark')
            g.tri(right, high, lip, 'Bark')
            g.tri(high, left, lip, 'Bark')
            g.tri(left, low, lip, 'Bark')

    crown = center(1.)
    collar = _ring(_move(crown, _UP, .32), radius*.89, n, pi*courses/n)
    _join(g, rings[-1], collar, 'Bark')
    _cap(g, collar, _move(crown, _UP, 1.03), 'LeafDark')
    return crown


def _rachis(g, base, a, start, end, length, width, mat, rng):
    """Integrate a bending, twisting midrib and return its stations and frames."""
    count = 6
    turn = rng.uniform(-.23, .23)
    roll = rng.uniform(-.38, .38)
    p = base
    stations = []
    for i in range(count+1):
        t = i/count
        if i:
            mid = (i-.5)/count
            p = _move(p, _radial(a+turn*mid, start+(end-start)*mid**1.35), length/count)
        tangent = _radial(a+turn*t, start+(end-start)*t**1.35)
        across = _radial(a+turn*t+pi/2)
        side = _unit(_move(across, _cross(tangent, across), roll*t))
        normal = _cross(tangent, side)
        w = width*(1.-.91*t)
        left, right = _move(p, side, -w), _move(p, side, w)
        keel = _move(p, normal, -.72*w)
        if i:
            g.quad(old_left, left, right, old_right, mat)
            if i <= 3:
                g.quad(old_right, right, keel, old_keel, mat)
                g.quad(old_keel, keel, left, old_left, mat)
        old_left, old_right, old_keel = left, right, keel
        stations.append((p, tangent, side, normal))
    return stations


def _feather(g, stations, length, mat, rng):
    # Pinnae alternate along the rib, cant above it, then sag under their own
    # weight. A staggered second rank breaks up the silhouette in profile.
    count = 11 if mat == 'DryLeaf' else 18
    for sign in (-1, 1):
        for i in range(count):
            t = (i+.5+.17*sign+rng.uniform(-.14, .14))/count
            f = (.15+.83*t)*(len(stations)-1)
            j = int(f)
            p, forward, side, up = (_mix(u, v, f-j)
                                    for u, v in zip(stations[j], stations[j+1]))
            span = length*(.047+.126*sin(pi*t)**.67)*(1.-.37*t)*rng.uniform(.86, 1.13)
            lift = rng.uniform(.06, .36) + .22*(i % 2)
            axis = _move(_move(side, up, sign*lift), forward, sign*(.34+.76*t*t))
            elbow = _move(p, axis, sign*.56*span)
            tip = _move(_move(p, axis, sign*span), _UP, -span*rng.uniform(.25, .66))
            w = length*.013*(1.-.46*t)
            edge = _move(forward, up, rng.uniform(-.5, .5))
            b, c = _move(elbow, edge, -w), _move(elbow, edge, w)
            shade = 'LeafLight' if mat == 'Leaf' and rng.random() < .14 else mat
            if sign < 0:
                b, c = c, b
            g.quad(_move(p, edge, -sign*.64*w), _move(p, edge, sign*.64*w), c, b, shade)
            if rng.random() < .13:
                g.tri(elbow, _move(tip, edge, -sign*w), b, shade)
                g.tri(c, _move(tip, edge, sign*.67*w), elbow, shade)
            else:
                g.tri(c, tip, b, shade)


def _fan_blade(g, frame, length, mat, rng):
    root, forward, side, up = frame
    dry = mat == 'DryLeaf'
    ribs = 11 if dry else 15
    spread = rng.uniform(1.14, 1.53) * (.69 if dry else 1.)
    sag = rng.uniform(.25, .52) if not dry else .74

    def ray(t, reach, pleat):
        direction = _move(tuple(cos(t*spread)*v for v in forward), side, sin(t*spread))
        p = _move(root, direction, length*reach)
        p = _move(p, up, length*(pleat+.14*t*t*reach))
        return _move(p, _UP, -length*sag*reach**3)

    left = ray(-1., .43, 0.)
    for i in range(ribs):
        t = (2*i+1)/ribs-1.
        reach = (1.-.32*t*t)*rng.uniform(.88, 1.1)
        right = ray(t+1/ribs, rng.uniform(.4, .66)*(1.-.32*t*t), 0.)
        ridge = ray(t, .63*(1.-.32*t*t), .055)
        tip = ray(t, reach, .025)
        g.tri(root, left, ridge, mat)
        g.tri(root, ridge, right, mat)
        # Serrations deepen into genuine V-shaped gaps between adjacent rays.
        lobe_l = ray(t-.34/ribs, reach*.93, 0.)
        lobe_r = ray(t+.34/ribs, reach*.91, 0.)
        g.tri(left, lobe_l, ridge, mat)
        g.tri(ridge, lobe_l, tip, mat)
        g.tri(ridge, lobe_r, right, mat)
        g.tri(tip, lobe_r, ridge, mat)
        left = right


def palm(g, x, y, z, h, seed, fan=False):
    """Date or Mexican fan palm, with the trunk/crown junction at z+h."""
    rng = Random(seed)
    crown = _trunk(g, (x, y, z), h, fan, rng)
    phase = rng.random()*tau
    live, dead = (23, 8) if fan else (21, 4)
    scale = rng.uniform(.91, 1.06)
    for i in range(live+dead):
        a = phase+i*_GOLDEN+rng.uniform(-.12, .12)
        age = i/(live-1)
        base = _move(crown, _UP, .67-.62*age)
        if i >= live:
            mat = 'DryLeaf'
            start = rng.uniform(-.88, -.38) if fan else rng.uniform(-.26, .07)
            end = rng.uniform(-2.13, -1.66)
            length = rng.uniform(.78, 1.25) if fan else rng.uniform(2.1, 3.05)
        else:
            mat = 'LeafLight' if age < .19 else ('LeafDark' if age > .74 else 'Leaf')
            start = 1.49-(1.48 if fan else 1.14)*age + rng.uniform(-.09, .09)
            end = start-(.18+.63*age if fan else .5+1.53*age)
            length = (1.57 if fan else 4.16)*(.58+.48*sin(2.23*age))*rng.uniform(.89, 1.11)
        length *= scale
        shaft = mat if mat == 'DryLeaf' else ('LeafDark' if age > .6 else 'Yucca')
        stations = _rachis(g, base, a, start, end, length, .068 if fan else .096, shaft, rng)
        if fan:
            _fan_blade(g, stations[-1], scale*rng.uniform(.86, 1.22), mat, rng)
        else:
            _feather(g, stations, length, mat, rng)


def agave(g, x, y, z, size, seed):
    """Rosette of fluted, recurved, lance-shaped leaves."""
    rng = Random(seed)
    phase = rng.random()*tau
    for i in range(39):
        t = i/38
        a = phase+i*_GOLDEN+rng.uniform(-.12, .12)
        out, side = _radial(a), _radial(a+pi/2)
        height = (1.-.89*t)*rng.uniform(.86, 1.) if i else 1.
        reach = (.035+.97*t**.71)*rng.uniform(.79, 1.12)
        width = (.043+.082*sin(2.42*t))*rng.uniform(.84, 1.1)
        twist = rng.uniform(-.13, .13)
        mat = 'Yucca' if i < 34 or rng.random() < .55 else 'LeafDark'
        for j, (s, w) in enumerate(((0., .33), (.41, 1.), (.78, .59), (1., 0.))):
            rise = height*s + .29*t*sin(pi*s)
            p = _move((x, y, z+size*rise), out, size*reach*(.09+.91*s**1.5))
            p = _move(p, side, size*twist*s*s)
            if j == 3:
                g.tri(old_left, p, old_mid, mat)
                g.tri(old_mid, p, old_right, mat)
                break
            half = size*width*w
            rim = _move(_move(p, out, -.4*half*(1.-t)), _UP, .45*half*t)
            left, right = _move(rim, side, -half), _move(rim, side, half)
            if j:
                g.quad(old_left, left, p, old_mid, mat)
                g.quad(old_mid, p, right, old_right, mat)
            old_left, old_mid, old_right = left, p, right


def cactus(g, x, y, z, size, seed):
    """Ribbed saguaro with swept elbows and rounded growing tips."""
    rng = Random(seed)
    phase = rng.random()*tau
    foot = (x, y, z)
    radius = size*rng.uniform(.063, .079)
    previous = None
    for t, r in ((0., .76), (.32, 1.), (.79, .94), (.949, .82), (.986, .51)):
        ring = _ring(_move(foot, _UP, size*t), radius*r, 16, phase, groove=.81)
        if previous:
            _join(g, previous, ring, 'Cactus')
        previous = ring
    _cap(g, previous, (x, y, z+size), 'Cactus')

    for i in range(2):
        a = phase+i*pi+rng.uniform(-.47, .47)
        out, side = _radial(a), _radial(a+pi/2)
        base = _move(foot, _UP, size*rng.uniform(.3, .48))
        extent = size*rng.uniform(.183, .26)
        height = size*rng.uniform(.24, .42)
        previous = None
        for d, rise, bend, r in ((.13, 0., 0., .63), (.66, .012, .32, .78),
                                 (.936, .065, 1.08, .8), (1., .121, pi/2, .76),
                                 (1., height/size-.042, pi/2, .71),
                                 (1., height/size-.012, pi/2, .44)):
            p = _move(_move(base, out, extent*d), _UP, size*rise)
            ring = _ring(p, radius*r, 12, 0., side, _radial(a, bend+pi/2), .81)
            if previous:
                _join(g, previous, ring, 'Cactus')
            previous = ring
        _cap(g, previous, _move(_move(base, out, extent), _UP, height), 'Cactus')


def _twig(g, p, q, radius):
    axis = _unit(tuple(b-a for a, b in zip(p, q)))
    u = _unit(_cross(axis, _UP))
    v = _cross(_UP, u)
    _join(g, _ring(p, radius, 3, 0., u, v), _ring(q, radius*.39, 3, 0., u, v), 'Bark')


def bush(g, x, y, z, size, seed):
    """Creosote: open woody vase with forked sprays of paired olive leaves."""
    rng = Random(seed)
    phase = rng.random()*tau
    foot = (x, y, z)
    for i in range(7):
        a = phase+i*_GOLDEN
        reach = (.16+.57*i/6)*rng.uniform(.83, 1.17)
        elbow = _move(_move(foot, _UP, size*rng.uniform(.23, .42)), _radial(a), size*reach*.56)
        _twig(g, foot, elbow, .021*size)
        for fork in (-1, 0, 1):
            yaw = a+fork*rng.uniform(.49, 1.04)
            height = 1. if not i and not fork else rng.uniform(.68, .93)-.19*reach
            top = _move(elbow, _radial(yaw), size*rng.uniform(.18, .39))
            top = (top[0], top[1], z+size*height)
            _twig(g, elbow, top, .009*size)
            for j in range(3):
                origin = _mix(elbow, top, .39+.25*j)
                angle = yaw+j*_GOLDEN
                for sense in (-1, 1):
                    b = angle+sense*.93
                    length = size*rng.uniform(.12, .205)
                    end = _move(origin, _radial(b, rng.uniform(.14, .86)), length)
                    end = (end[0], end[1], min(end[2], z+size))
                    mid = _mix(origin, end, .63)
                    side = _radial(b+pi/2, rng.uniform(-.34, .34))
                    mat = rng.choice(('LeafDark', 'Leaf', 'Leaf', 'Yucca', 'LeafLight'))
                    g.quad(origin, _move(mid, side, -.31*length), end,
                           _move(mid, side, .31*length), mat)
