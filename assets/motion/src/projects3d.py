"""One small 3D loop per portfolio project (all but MEDS, which has its own), shown in the project popup.

Same look as the MEDS loops: pure black (dark) or pure white (light) background, so the page's
screen / multiply blend drops it out. No text, no logos; each scene is an illustration, not the app.
Writes d3-<id>-<theme>.mp4 and d3-<id>-poster-<theme>.jpg.
Usage: blender -b -P projects3d.py -- OUT_DIR [id,id|all] [dark|light ...] [--stills 1,49]
"""
import math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(args[0]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
FPS, FRAMES = 24, 96  # 4 s loop
TAU = math.tau

MATS = {}


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c], 1)


def mat(color, glow=0.0, rough=0.4, metal=0.0):
    key = (color, glow, rough, metal)
    if key not in MATS:
        m = MATS[key] = bpy.data.materials.new(color)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb(color)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if glow:
            b.inputs["Emission Color"].default_value = srgb(color)
            b.inputs["Emission Strength"].default_value = glow
    return MATS[key]


def put(o, loc, m, parent=None):
    o.location, o.parent = loc, parent
    if m:
        o.data.materials.append(m)
    return o


def box(loc, size, m, parent=None, bevel=0.06):
    """A rounded box; size is (width, depth, height)."""
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("box")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("box", me)
    bpy.context.scene.collection.objects.link(o)
    if bevel:
        mod = o.modifiers.new("b", "BEVEL")
        mod.width, mod.segments = min(bevel, min(size) * 0.45), 4
    return put(o, loc, m, parent)


def ball(loc, r, m, parent=None, squash=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1)
    o = bpy.context.object
    o.scale = tuple(r * s for s in squash)
    bpy.ops.object.shade_smooth()
    return put(o, loc, m, parent)


def cyl(loc, r, depth, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=depth)
    o = bpy.context.object
    o.rotation_euler = rot
    return put(o, loc, m, parent)


def torus(loc, r, thick, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=72)
    o = bpy.context.object
    o.rotation_euler = rot
    return put(o, loc, m, parent)


def tube(pts, thick, m, parent=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.use_fill_caps = "3D", thick, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    o = bpy.data.objects.new("tube", cu)
    bpy.context.scene.collection.objects.link(o)
    return put(o, loc, m, parent)


def group(loc=(0, 0, 0)):
    o = bpy.data.objects.new("group", None)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


def anim(o, attr, fn):
    """Keyframe o.attr = fn(t) on every frame, t running 0..1 once per loop."""
    for f in range(1, FRAMES + 1):
        setattr(o, attr, fn((f - 1) / FRAMES))
        o.keyframe_insert(attr, frame=f)


def path(points, q):
    """The point a fraction q of the way along a polyline."""
    seg = [(Vector(a), Vector(b)) for a, b in zip(points, points[1:])]
    d = q * sum((b - a).length for a, b in seg)
    for a, b in seg:
        if d <= (b - a).length:
            return a.lerp(b, d / (b - a).length)
        d -= (b - a).length
    return seg[-1][1]


def packets(points, m, n=2, r=0.11, speed=1):
    """Dots travelling along a path, shrinking away at both ends."""
    for i in range(n):
        o = ball(points[0], r, m)
        anim(o, "location", lambda t, i=i: path(points, (t * speed + i / n) % 1))
        anim(o, "scale", lambda t, i=i: (r * min(1, 6 * math.sin(math.pi * ((t * speed + i / n) % 1))),) * 3)


def pulse(t, at, width=0.12):
    """0..1 bump around phase `at`, wrapping."""
    d = min(abs(t - at), 1 - abs(t - at))
    return math.exp(-(d / width) ** 2)


def tick(loc, m, parent=None, s=1.0):
    return tube([(-0.28 * s, 0, 0.02 * s), (-0.07 * s, 0, -0.2 * s), (0.3 * s, 0, 0.22 * s)], 0.07 * s, m, parent, loc)


def cross(loc, m, parent=None):
    g = group(loc)
    g.parent = parent
    for x in (-1, 1):
        tube([(-0.22, 0, -0.22 * x), (0.22, 0, 0.22 * x)], 0.07, m, g)
    return g


def phone(loc, c):
    g = group(loc)
    box((0, 0, 0), (1.25, 0.18, 2.3), c["body"], g, 0.2)
    box((0, -0.095, 0), (1.09, 0.02, 2.1), c["screen"], g, 0.12)
    return g


# ---------- the shared character: every scene's main object has a face, bounces, and sparkles when its result shows ----------

def face(parent, loc, c, size=1.0, sad=False, blink=0.3):
    """Two blinking eyes and a mouth on the camera side (-Y) of parent; size 1 is about one unit wide."""
    g = group(loc)
    g.parent = parent
    for x in (-0.24, 0.24):
        eye = group((x * size, 0, 0.1 * size))
        eye.parent = g
        ball((0, 0, 0), 0.17 * size, c["white"], eye, (1, 0.35, 1.15))
        ball((0.02 * size, -0.07 * size, -0.015 * size), 0.085 * size, c["ink"], eye, (1, 0.4, 1.15))
        ball((0.05 * size, -0.11 * size, 0.035 * size), 0.028 * size, c["white"], eye)
        anim(eye, "scale", lambda t: (1, 1, max(0.08, 1 - pulse(t, blink, 0.025) - pulse(t, (blink + 0.55) % 1, 0.025))))
    lift = 0.11 if sad else -0.11
    tube([(k * 0.055 * size, -0.02 * size, (-0.19 - lift * (k / 3) ** 2 + max(lift, 0)) * size) for k in range(-3, 4)], 0.033 * size, c["ink"], g)
    return g


def bounce(o, amount=0.06, beats=2):
    """Squash and stretch: taller as it gets thinner."""
    def size(t):
        k = amount * math.sin(TAU * beats * t)
        return (1 - 0.6 * k, 1 - 0.6 * k, 1 + k)
    anim(o, "scale", size)


def sparkles(c, spots, at=0.66):
    """Four-point stars that pop one after another around the moment the poster is taken."""
    for i, (x, y, z, r) in enumerate(spots):
        g = group((x, y, z))
        ball((0, 0, 0), r, c["spark"], g, (0.2, 0.2, 1))
        ball((0, 0, 0), r, c["spark"], g, (1, 0.2, 0.2))
        phase = (at + (i - 1) * 0.09) % 1
        anim(g, "scale", lambda t, phase=phase: (max(0.001, pulse(t, phase, 0.11)),) * 3)
        anim(g, "rotation_euler", lambda t: (0, TAU * t, 0))


# ---------- scenes ----------

def ipetro(c):
    photo = group((-2.0, 0, 0))
    box((0, 0, 0), (2.6, 0.14, 2.2), c["panel"], photo)
    cyl((0, -0.2, -0.05), 0.42, 2.2, c["metal"], photo, (0, math.pi / 2, 0))
    for x in (-0.75, 0.75):
        torus((x, -0.2, -0.05), 0.44, 0.06, c["body"], photo, (0, math.pi / 2, 0))
    tube([(-0.35, -0.66, 0.1), (-0.12, -0.67, -0.08), (0.04, -0.67, 0.06), (0.22, -0.67, -0.14), (0.38, -0.65, -0.02)],
         0.035, c["red"], photo)
    glass = group()
    torus((0, 0, 0), 0.55, 0.075, c["accent"], glass, (math.pi / 2, 0, 0))
    tube([(0.4, 0, -0.4), (0.85, 0, -0.85)], 0.09, c["accent"], glass)
    anim(glass, "location", lambda t: (-2.0 + 0.45 * math.sin(TAU * t), -0.95, 0.05 + 0.28 * math.cos(TAU * t)))
    report = group((2.1, 0, 0))
    box((0, 0, 0), (1.9, 0.12, 2.6), c["paper"], report)
    box((0, -0.08, 0.95), (1.4, 0.04, 0.22), c["accent"], report, 0.02)
    for i, w in enumerate((1.4, 1.1, 1.3)):
        box((-(1.4 - w) / 2, -0.08, 0.45 - i * 0.34), (w, 0.04, 0.12), c["line"], report, 0.02)
    face(report, (-0.3, -0.1, -0.78), c, 0.9)
    seal = group((2.85, -0.25, -0.95))
    cyl((0, 0, 0), 0.48, 0.12, c["green"], seal, (math.pi / 2, 0, 0))
    tick((0, -0.1, 0), c["white"], seal)
    anim(seal, "scale", lambda t: (min(1, max(0.01, (t - 0.45) * 7) if t < 0.92 else (1 - t) * 12 + 0.01),) * 3)
    packets([(-0.55, -0.2, 0), (1.0, -0.2, 0)], c["accent"], 3)
    sparkles(c, ((3.45, -0.4, 1.35, 0.32), (0.75, -0.4, 1.45, 0.22), (3.5, -0.4, -0.2, 0.2)))


def suptulang(c):
    table = group((-2.5, 0, -0.2))
    cyl((0, 0, -0.9), 1.0, 0.16, c["wood"], table)
    cyl((0, 0, -1.3), 0.14, 0.7, c["metal"], table)
    qr = group((-2.5, -0.1, 0.0))
    box((0, 0, 0), (1.2, 0.12, 1.45), c["paper"], qr)
    rnd = random.Random(7)  # a QR-looking pattern that deliberately scans as nothing
    for i in range(7):
        for j in range(7):
            if rnd.random() < 0.5:
                box((-0.36 + i * 0.12, -0.08, -0.36 + j * 0.12), (0.11, 0.03, 0.11), c["ink"], qr, 0)
    anim(qr, "rotation_euler", lambda t: (0, 0, 0.3 * math.sin(TAU * t)))
    bowl = group((0.0, -0.2, -0.55))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.15)
    o = bpy.context.object
    for v in o.data.vertices:  # flatten the top half into the soup surface
        if v.co.z > 0:
            v.co.x, v.co.y, v.co.z = v.co.x * 0.97, v.co.y * 0.97, 0.0
    bpy.ops.object.shade_smooth()
    put(o, (0, 0, 0), c["accent"], bowl)
    cyl((0, 0, 0.02), 0.98, 0.04, c["soup"], bowl)
    torus((0, 0, 0.03), 1.11, 0.07, c["paper"], bowl)
    tube([(0.15, 0, 0.0), (0.75, -0.1, 0.75)], 0.13, c["paper"], bowl)
    for dx in (-0.1, 0.12):
        ball((0.75 + dx, -0.1, 0.8 + abs(dx) * 0.4), 0.16, c["paper"], bowl)
    face(bowl, (-0.05, -1.14, -0.46), c, 1.15)
    bounce(bowl, 0.05)
    for i, x in enumerate((-0.45, -0.05)):
        s = tube([(x + 0.12 * math.sin(k * 0.8), 0, 0.2 + k * 0.11) for k in range(12)], 0.035, c["line"], None, (0, -0.2, -0.45))
        anim(s, "location", lambda t, i=i: (0.07 * math.sin(TAU * t + i * 2), -0.2, -0.45 + 0.12 * math.sin(TAU * t + i)))
    screen = group((2.55, 0, 0.1))
    box((0, 0, 0), (1.9, 0.16, 1.7), c["body"], screen, 0.12)
    box((0, -0.09, 0), (1.66, 0.02, 1.46), c["screen"], screen)
    box((0, 0, -1.05), (0.18, 0.16, 0.45), c["metal"], screen)
    for i, col in enumerate(("amber", "accent", "green")):
        bar = box((0, -0.13, 0.42 - i * 0.42), (1.35, 0.05, 0.26), c[col], screen, 0.05)
        anim(bar, "scale", lambda t, i=i: (0.15 + 0.85 * max(0, min(1, (t - 0.15 - i * 0.2) * 5, (1 - t) * 10)), 1, 1))  # drains at the end so the loop has no snap
    packets([(-1.8, -0.5, 0.6), (-0.6, -0.7, 1.6), (1.0, -0.7, 1.6), (1.8, -0.4, 0.8)], c["accent"], 3)
    sparkles(c, ((3.6, -0.4, 1.25, 0.3), (1.35, -0.4, 1.9, 0.2), (-1.4, -0.4, -0.2, 0.22)))


def nanadash(c):
    p = phone((-2.6, 0, 0.1), c)
    tube([(-0.38, -0.14, 0.32), (-0.22, -0.14, 0.3), (-0.1, -0.14, -0.15), (0.28, -0.14, -0.15), (0.38, -0.14, 0.18), (-0.19, -0.14, 0.18)],
         0.04, c["accent"], p)
    for x in (-0.05, 0.24):
        ball((x, -0.14, -0.33), 0.07, c["accent"], p)
    for i, col in enumerate(("amber", "red", "green")):
        item = box((0, 0, 0), (0.26, 0.2, 0.26), c[col])
        anim(item, "location", lambda t, i=i: (-2.6 + (i - 1) * 0.12, -0.45, 1.75 - 1.6 * ((t + i / 3) % 1)))
        anim(item, "scale", lambda t, i=i: (min(1, 5 * math.sin(math.pi * ((t + i / 3) % 1))),) * 3)
    box((0.4, 0, -1.35), (7.4, 1.2, 0.1), c["road"], None, 0.03)
    for i in range(7):
        dash = box((0, -0.3, -1.28), (0.45, 0.1, 0.03), c["paper"], None, 0)
        anim(dash, "location", lambda t, i=i: (-2.8 + ((i - t) % 7) * 0.98, -0.3, -1.28))
    van = group()
    box((-0.25, 0, 0.1), (1.45, 0.8, 1.0), c["accent"], van, 0.14)
    box((0.75, 0, -0.05), (0.6, 0.78, 0.7), c["paper"], van, 0.18)
    box((0.83, -0.4, 0.08), (0.32, 0.03, 0.26), c["screen"], van, 0.02)
    face(van, (-0.25, -0.43, 0.16), c, 1.05)
    for x in (-0.65, 0.65):
        for y in (-0.42, 0.42):
            w = group((x, y, -0.45))
            w.parent = van
            cyl((0, 0, 0), 0.28, 0.16, c["ink"], w, (math.pi / 2, 0, 0))
            box((0, -0.09 if y < 0 else 0.09, 0), (0.34, 0.03, 0.07), c["paper"], w, 0)
            anim(w, "rotation_euler", lambda t: (0, TAU * 3 * t, 0))
    anim(van, "location", lambda t: (0.35 - 0.7 * math.cos(TAU * t), 0, -0.55 + 0.04 * abs(math.sin(TAU * 4 * t))))
    sparkles(c, ((3.05, -0.4, 1.2, 0.3), (2.0, -0.4, 0.75, 0.2), (3.8, -0.4, 0.4, 0.18)))
    home = group((3.05, 0.5, -0.45))
    box((0, 0, -0.25), (1.2, 0.8, 1.1), c["panel"], home)
    tube([(-0.72, -0.45, 0.3), (0, -0.45, 0.95), (0.72, -0.45, 0.3)], 0.1, c["red"], home)
    box((0, -0.42, -0.5), (0.35, 0.05, 0.6), c["wood"], home)


def clinic(c):
    for x, name in ((-2.9, "patient"), (2.9, "doctor")):
        p = group((x, 0, 0))  # desktop clients (Java Swing), so monitors rather than phones
        box((0, 0, 0), (1.75, 0.16, 1.4), c["body"], p, 0.1)
        box((0, -0.09, 0), (1.55, 0.02, 1.2), c["screen"], p, 0.03)
        box((0, -0.11, 0.48), (1.55, 0.02, 0.18), c["panel"], p, 0.02)  # window title bar
        box((0, 0, -0.9), (0.2, 0.14, 0.45), c["metal"], p)
        box((0, 0, -1.15), (0.9, 0.5, 0.1), c["metal"], p, 0.04)
        for i in range(3):
            box((0, -0.12, 0.17 - i * 0.29), (1.15, 0.03, 0.19), c["line"], p, 0.03)
        slot = box((0, -0.14, -0.12), (1.15, 0.04, 0.19), c["accent"], p, 0.03)
        at = 0.05 if name == "patient" else 0.75
        anim(slot, "scale", lambda t, at=at: (1 + 0.14 * pulse(t, at), 1, 1 + 0.3 * pulse(t, at)))
    for i in range(3):
        unit = group((-0.6, 0, -0.55 + i * 0.55))
        box((0, 0, 0), (1.3, 0.8, 0.45), c["body"], unit, 0.08)
        led = ball((0.42, -0.43, 0), 0.07, c["green"], unit)
        anim(led, "scale", lambda t, i=i: (0.07 * (0.5 + 0.7 * pulse((t * 4) % 1, i / 3, 0.18)),) * 3)
        box((-0.2, -0.41, 0), (0.55, 0.02, 0.06), c["line"], unit, 0)
    db = group((0.95, 0, -0.55))
    for i in range(3):
        cyl((0, 0, i * 0.4), 0.55, 0.32, c["accent2"], db)
    face(db, (0, -0.57, 0.42), c, 0.9)
    bounce(db, 0.04)
    sparkles(c, ((-0.95, -0.4, 1.75, 0.22), (1.35, -0.4, 1.6, 0.28), (3.85, -0.4, 1.25, 0.2)))
    plus = group((0.1, -0.2, 1.55))
    for size in ((0.8, 0.25, 0.26), (0.26, 0.25, 0.8)):
        box((0, 0, 0), size, c["red"], plus, 0.07)
    anim(plus, "rotation_euler", lambda t: (0, 0, 0.5 * math.sin(TAU * t)))
    packets([(-2.2, -0.6, 0.0), (-1.3, -0.7, 0.0), (-0.6, -0.6, 0.0)], c["accent"], 2)
    packets([(1.3, -0.6, 0.0), (2.2, -0.6, 0.0)], c["amber"], 2)


def sims(c):
    box((-0.9, 0, -0.95), (5.2, 1.1, 0.3), c["body"], None, 0.14)
    for i in range(9):
        cyl((-3.2 + i * 0.57, -0.58, -0.95), 0.11, 0.08, c["metal"], None, (math.pi / 2, 0, 0))
    for x in (-3.1, 1.3):
        box((x, 0, -1.45), (0.18, 0.9, 0.7), c["metal"])
    for i in range(3):
        g = group()
        box((0, 0, 0), (0.75, 0.75, 0.7), c["wood"], g)
        box((0, -0.39, -0.19), (0.4, 0.02, 0.2), c["paper"], g, 0)
        for k in range(6):
            box((-0.14 + k * 0.056, -0.41, -0.19), (0.02 + 0.012 * (k % 2), 0.01, 0.14), c["ink"], g, 0)
        face(g, (0, -0.4, 0.13), c, 0.72, blink=0.2 + i * 0.13)
        anim(g, "location", lambda t, i=i: (-3.0 + 4.2 * ((t + i / 3) % 1), 0, -0.45))
        anim(g, "scale", lambda t, i=i: (min(1, 6 * math.sin(math.pi * ((t + i / 3) % 1))),) * 3)
    for y in (-0.65, 0.65):
        box((-0.9, y, -0.1), (0.16, 0.16, 1.9), c["accent2"])
    box((-0.9, 0, 0.9), (0.4, 1.5, 0.3), c["accent2"])
    beam = box((-0.9, -0.45, 0.25), (0.04, 0.04, 1.05), c["red"], None, 0)
    anim(beam, "scale", lambda t: (1 + 1.5 * pulse((t * 3) % 1, 0.5, 0.15), 1, 1))
    for i, h in enumerate((1.7, 1.25, 0.8)):
        bar = box((0, 0, 0), (0.38, 0.4, 1), c[("green", "accent", "amber")[i]], None, 0.06)
        level = lambda t, h=h: h * (1 - 0.55 * min(1, t * 1.4)) if t < 0.85 else h * (0.45 + 0.55 * (t - 0.85) / 0.15)
        anim(bar, "scale", lambda t, level=level: (1, 1, level(t)))
        anim(bar, "location", lambda t, i=i, level=level: (2.2 + i * 0.55, 0, -1.3 + level(t) / 2))
    warn = group((2.75, -0.2, 1.15))
    tube([(-0.45, 0, -0.35), (0.45, 0, -0.35), (0, 0, 0.45), (-0.45, 0, -0.35), (0.45, 0, -0.35)], 0.075, c["amber"], warn)
    box((0, 0, 0.02), (0.11, 0.1, 0.3), c["amber"], warn, 0.03)
    ball((0, 0, -0.22), 0.065, c["amber"], warn)
    anim(warn, "scale", lambda t: (0.75 + 0.45 * pulse(t, 0.72, 0.1),) * 3)
    sparkles(c, ((1.95, -0.5, 1.6, 0.24), (3.55, -0.4, 0.65, 0.2), (-2.6, -0.4, 0.9, 0.22)))


def network(c):
    sites = ((0, 0.9, 0.35, 3), (-2.8, -0.6, -0.85, 2), (2.8, -0.6, -0.85, 2))  # head office, two branches
    for x, y, z, floors in sites:
        h = 0.42 * floors
        box((x, y, z + h / 2 - 0.2), (1.25, 0.8, h), c["panel"])
        if floors == 3:
            face(None, (x, y - 0.44, z + 0.45), c, 1.15)
        for f in range(floors if floors < 3 else 0):
            for k in (-1, 0, 1):
                box((x + k * 0.36, y - 0.42, z + 0.0 + f * 0.42), (0.22, 0.03, 0.18), c["accent"], None, 0.02)
        torus((x, y, z - 0.35), 0.95, 0.04, c["accent2"])
    hq, a, b = [Vector((x, y - 0.5, z - 0.3)) for x, y, z, _ in sites]
    for p, q, m in ((hq, a, c["amber"]), (hq, b, c["green"]), (a, b, c["red"])):
        low = (p + q) / 2 + Vector((0, -0.3, -0.25))
        tube([p, low, q], 0.028, c["line"])
        packets([p, low, q], m, 2)
        packets([q, low, p], c["accent"], 1)
    sparkles(c, ((1.15, 0.2, 1.75, 0.28), (-1.3, 0.2, 1.3, 0.2), (3.55, -0.9, 0.35, 0.2)))


def farmintel(c):
    def apple(skin, spots, sad=False):
        g = group((-2.6, 0, -0.1))
        for x in (-0.18, 0.18):
            ball((x, 0, 0), 0.75, skin, g, (0.95, 0.95, 1.05))
        tube([(0, 0, 0.65), (0.08, 0, 1.0), (0.2, 0, 1.12)], 0.05, c["wood"], g)
        ball((0.38, 0, 0.98), 0.2, c["green"], g, (1.4, 0.4, 0.65))
        for x, z, r in spots:
            ball((x, -0.7, z), r, c["rot"], g, (1, 0.35, 0.8))
        face(g, (0, -0.75, 0.02), c, 1.05, sad)
        return g

    fresh = apple(c["red"], ())
    bad = apple(c["bruise"], ((-0.52, -0.2, 0.17), (0.42, -0.34, 0.2), (0.0, -0.52, 0.11), (0.34, 0.45, 0.1)), sad=True)
    # first half of the loop: healthy fruit and a tick; second half: rotten fruit and a cross
    size = lambda on: max(0.001, min(1, on * 5))
    first = lambda t: size(min(t, 0.5 - t) + 0.05) if t < 0.55 else (size(t - 0.95) if t > 0.95 else 0.001)
    second = lambda t: size(min(t - 0.45, 1.0 - t)) if t > 0.45 else 0.001
    for o, fn in ((fresh, first), (bad, second)):
        anim(o, "scale", lambda t, fn=fn: (fn(t),) * 3)
    layers = [[(x, 0, (i - (n - 1) / 2) * 0.7) for i in range(n)] for x, n in ((-0.8, 3), (0.2, 4), (1.2, 2))]
    for l0, l1 in zip(layers, layers[1:]):
        for p in l0:
            for q in l1:
                tube([p, q], 0.014, c["line"])
    for li, layer in enumerate(layers):
        for p in layer:
            n = ball(p, 0.17, c["accent"])
            anim(n, "scale", lambda t, li=li: (0.17 * (1 + 0.45 * pulse((t * 2) % 1, 0.25 + li * 0.2, 0.09)),) * 3)
    packets([(-1.75, -0.2, 0), (-0.95, -0.2, 0)], c["accent"], 2, speed=2)
    for fn, col, mark in ((first, "green", tick), (second, "red", cross)):
        g = group((2.75, 0, 0))
        cyl((0, 0, 0), 0.75, 0.14, c[col], g, (math.pi / 2, 0, 0))
        m = mark((0, -0.14, 0), c["white"], g)
        m.scale = (1.5, 1.5, 1.5)
        anim(g, "scale", lambda t, fn=fn: (fn(t),) * 3)
    sparkles(c, ((3.6, -0.4, 0.85, 0.28), (2.0, -0.4, 0.95, 0.2), (-3.55, -0.4, 0.85, 0.22)), at=0.3)


def events(c):
    ticket = group()
    box((0, 0, 0), (2.3, 0.14, 1.25), c["amber"], ticket, 0.1)
    box((0.55, -0.09, 0), (0.05, 0.02, 1.05), c["paper"], ticket, 0)
    face(ticket, (-0.38, -0.1, 0.02), c, 1.25)
    ball((0.86, -0.09, 0), 0.17, c["red"], ticket, (1, 0.2, 1))
    anim(ticket, "location", lambda t: (-2.2, -0.2, 0.15 + 0.2 * math.sin(TAU * t)))
    anim(ticket, "rotation_euler", lambda t: (0, -0.12 + 0.08 * math.sin(TAU * t), 0.45 * math.sin(TAU * t)))
    box((1.95, 0, -1.3), (3.2, 0.7, 0.12), c["metal"], None, 0.04)
    for i, h in enumerate((0.8, 1.3, 1.8, 2.4)):
        bar = box((0, 0, 0), (0.5, 0.5, 1), c[("accent2", "accent", "accent", "green")[i]], None, 0.07)
        level = lambda t, i=i, h=h: max(0.08, h * min(1, max(0, (t - i * 0.12) * 3))) if t < 0.9 else max(0.08, h * (1 - t) * 10)
        anim(bar, "scale", lambda t, level=level: (1, 1, level(t)))
        anim(bar, "location", lambda t, i=i, level=level: (0.85 + i * 0.72, 0, -1.24 + level(t) / 2))
    packets([(-1.0, -0.3, 0.2), (0.0, -0.5, 1.1), (0.9, -0.3, 0.6)], c["green"], 3, 0.13)
    sparkles(c, ((3.65, -0.4, 1.55, 0.3), (1.35, -0.4, 1.1, 0.2), (-3.55, -0.4, 1.05, 0.22)))


SCENES = dict(ipetro=ipetro, suptulang=suptulang, nanadash=nanadash, clinic=clinic, sims=sims, network=network,
              farmintel=farmintel, events=events)


def build(name, dark):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    c = {k: mat(v) for k, v in dict(
        body="#4b5575", panel="#64748b", metal="#94a3b8", line="#94a3b8", ink="#111827", wood="#b7791f",
        paper="#dbe3f0" if dark else "#c3cede", white="#ffffff", road="#475569", soup="#c2560c", bruise="#a16207",
        rot="#3f2a14", amber="#f59e0b", red="#ef4444", green="#22c55e", accent2="#6d7cff").items()}
    c["screen"] = mat("#0d1424", rough=0.15)
    c["spark"] = mat("#ffc53d" if dark else "#e8930c", 0.9 if dark else 0.2)
    c["accent"] = mat("#00d4a8" if dark else "#009d7c", 0.5 if dark else 0.15)
    SCENES[name](c)

    target = Vector((0, 0, 0))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 55
    s.collection.objects.link(cam)
    s.camera = cam

    def eye(t):  # a small swing, always in front
        a = math.radians(14) * math.sin(TAU * t) - math.pi / 2
        return Vector((math.cos(a) * 13.2, math.sin(a) * 13.2, 3.2 + 0.4 * math.cos(TAU * t)))

    anim(cam, "location", eye)
    anim(cam, "rotation_euler", lambda t: (target - eye(t)).to_track_quat("-Z", "Y").to_euler())

    for loc, power, color in (((-4, -5, 5), 650, "#ffffff"), ((5, 3, 3), 420, "#7c8cff"), ((-3, 4, 1), 260, "#00d4a8")):
        light = bpy.data.lights.new("l", "AREA")
        light.energy, light.size, light.color = power, 4, srgb(color)[:3]
        o = bpy.data.objects.new("l", light)
        o.location = loc
        o.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)

    # the camera sees pure black / white; surfaces are lit by a dim grey so both themes look the same
    w = s.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    n, link = w.node_tree.nodes, w.node_tree.links.new
    seen, fill = n.new("ShaderNodeBackground"), n.new("ShaderNodeBackground")
    seen.inputs[0].default_value = (0, 0, 0, 1) if dark else (1, 1, 1, 1)
    seen.inputs[1].default_value = 1.0 if dark else 1.15
    fill.inputs[0].default_value = (0.25, 0.27, 0.32, 1)
    lp, mix = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMixShader")
    link(lp.outputs["Is Camera Ray"], mix.inputs[0])
    link(fill.outputs[0], mix.inputs[1])
    link(seen.outputs[0], mix.inputs[2])
    link(mix.outputs[0], n["World Output"].inputs[0])

    s.view_settings.view_transform = "Standard"  # keeps the background exactly #000 / #fff
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = 768, 432
    s.render.fps, s.frame_start, s.frame_end = FPS, 1, FRAMES
    return s


stills = []
if "--stills" in args:  # preview chosen frames without rendering the whole loop
    i = args.index("--stills")
    stills, args = [int(x) for x in args[i + 1].split(",")], args[:i]
names = list(SCENES) if len(args) < 2 or args[1] == "all" else args[1].split(",")

for name in names:
    for theme in args[2:] or ["dark", "light"]:
        s = build(name, theme == "dark")
        img = s.render.image_settings
        img.file_format = "PNG"
        for f in stills:
            s.frame_set(f)
            s.render.filepath = str(OUT / f"still-{name}-{theme}-{f:03}.png")
            bpy.ops.render.render(write_still=True)
        if stills:
            continue
        img.file_format, img.quality = "JPEG", 88
        s.frame_set(FRAMES * 2 // 3 + 1)  # late enough that each scene has its result showing
        s.render.filepath = str(OUT / f"d3-{name}-poster-{theme}.jpg")
        bpy.ops.render.render(write_still=True)
        img.media_type = "VIDEO"
        img.file_format = "FFMPEG"
        ff = s.render.ffmpeg
        ff.format, ff.codec, ff.constant_rate_factor, ff.audio_codec = "MPEG4", "H264", "LOW", "NONE"
        s.render.filepath = str(OUT / f"d3-{name}-{theme}.mp4")
        bpy.ops.render.render(animation=True)
        print("built", s.render.filepath)
