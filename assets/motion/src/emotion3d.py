"""3D loop for the MEDS case study: a phone scanning a face, the seven emotions floating around it,
a beating heart and pulse rings, the camera circling.

Pure black (dark theme) or pure white (light theme) background, so the page's screen / multiply blend
drops it out, like the other loops. Writes emotion-<theme>.mp4 and emotion-poster-<theme>.png.
Usage: blender -b -P emotion3d.py -- OUT_DIR [dark|light ...] [--stills 1,37,73]
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(args[0]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
FPS, FRAMES, BEAT = 24, 144, 24  # 6 s loop, one beat a second (60 bpm)


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c], 1)


def mat(name, color, rough=0.35, metal=0.0, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if glow:
        b.inputs["Emission Color"].default_value = srgb(color)
        b.inputs["Emission Strength"].default_value = glow
    return m


def box(size, loc, m, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = bevel, 3
    o.data.materials.append(m)
    return o


def heart(m):
    """A round 3D heart: a sphere pushed into the heart outline."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1)
    o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co
        r = math.hypot(x, z)
        t = math.atan2(x, z)
        hx = math.sin(t) ** 3
        hz = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
        v.co = (hx * r, y * 0.48, hz * r)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    return o


def prism(w, h, r, depth, loc, m):
    """A rounded rectangle slab standing upright (the phone body and its screen)."""
    pts = []
    for cx, cz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(13):
            t = math.radians(start + i * 7.5)
            pts.append((cx * (w / 2 - r) + r * math.cos(t), cz * (h / 2 - r) + r * math.sin(t)))
    n = len(pts)
    verts = [(x, -depth / 2, z) for x, z in pts] + [(x, depth / 2, z) for x, z in pts]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("prism")
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    o = bpy.data.objects.new("prism", me)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


def tube(pts, thick, m, parent=None):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.use_fill_caps = "3D", thick, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    cu.materials.append(m)
    o = bpy.data.objects.new("tube", cu)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    return o


def ball(loc, size, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=loc)
    o = bpy.context.object
    o.scale, o.parent = size, parent
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    return o


R = 0.6  # emotion head radius


def on_head(x, z, lift=0.02):
    """Point on the front of a head; x and z are fractions of the radius."""
    return (x * R, -math.sqrt(max(0.05, 1 - x * x - z * z)) * R - lift, z * R)


def line(head, m, points, thick=0.042):
    dense = []
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        dense += [on_head(x0 + (x1 - x0) * i / 6, z0 + (z1 - z0) * i / 6) for i in range(6)]
    dense.append(on_head(*points[-1]))
    tube(dense, thick, m, head)


def arc(cx, cz, w, bend, n=9):
    """A mouth or brow: bend > 0 smiles (corners up), bend < 0 frowns."""
    return [(cx - w + 2 * w * i / n, cz + bend * ((2 * i / n - 1) ** 2 - 0.5)) for i in range(n + 1)]


def emotion(name, color, ink, white):
    """An original 3D head for one of the seven classes in the MEDS models labels.txt."""
    head = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(head)
    ball((0, 0, 0), (R, R, R), mat(name, color, 0.4), head)

    def eyes(size=0.085):
        for x in (-0.34, 0.34):
            ball(on_head(x, 0.14), (size * R * 1.6, size * R, size * R * 1.9), ink, head)

    def wide_eyes(pupil):
        for x in (-0.34, 0.34):
            ball(on_head(x, 0.13, -0.02), (0.13, 0.07, 0.15), white, head)
            ball(on_head(x, 0.13, 0.06), (pupil, pupil, pupil), ink, head)

    def mouth_open(cx, cz, w, h):
        ball(on_head(cx, cz, -0.02), (w * R, 0.08, h * R), ink, head)

    if name == "happy":
        for x in (-0.34, 0.34):
            line(head, ink, arc(x, 0.18, 0.17, -0.18))
        line(head, ink, arc(0, -0.34, 0.5, 0.36), 0.065)
    elif name == "sad":
        eyes()
        line(head, ink, [(-0.55, 0.32), (-0.18, 0.5)])
        line(head, ink, [(0.18, 0.5), (0.55, 0.32)])
        line(head, ink, arc(0, -0.45, 0.36, -0.32), 0.055)
        ball(on_head(-0.42, -0.14, 0.05), (0.07, 0.05, 0.12), mat("tear", "#e0f2fe", 0.1, 0.0, 0.5), head)
    elif name == "angry":
        eyes()
        line(head, ink, [(-0.62, 0.52), (-0.14, 0.27)], 0.065)
        line(head, ink, [(0.14, 0.27), (0.62, 0.52)], 0.065)
        line(head, ink, arc(0, -0.42, 0.34, -0.24), 0.06)
    elif name == "surprise":
        wide_eyes(0.07)
        line(head, ink, arc(-0.34, 0.55, 0.19, -0.14))
        line(head, ink, arc(0.34, 0.55, 0.19, -0.14))
        mouth_open(0, -0.42, 0.22, 0.29)
    elif name == "fear":
        wide_eyes(0.042)
        line(head, ink, [(-0.55, 0.42), (-0.16, 0.6)])
        line(head, ink, [(0.16, 0.6), (0.55, 0.42)])
        mouth_open(0, -0.43, 0.34, 0.14)
    elif name == "disgust":
        line(head, ink, [(-0.52, 0.24), (-0.18, 0.13), (-0.52, 0.02)])
        line(head, ink, [(0.52, 0.24), (0.18, 0.13), (0.52, 0.02)])
        line(head, ink, [(-0.46, -0.42), (-0.22, -0.28), (0.02, -0.42), (0.24, -0.28), (0.46, -0.4)], 0.055)
        ball(on_head(0.12, -0.55, 0.0), (0.09, 0.06, 0.11), mat("tongue", "#f472b6", 0.4), head)
    else:  # neutral
        eyes()
        line(head, ink, [(-0.34, -0.38), (0.34, -0.38)], 0.055)
    return head


# name, colour, where it floats (x, height) around the phone
EMOTIONS = (
    ("happy", "#facc15", (-1.8, 1.25)), ("surprise", "#fb923c", (1.8, 1.25)),
    ("sad", "#60a5fa", (-3.25, 0.45)), ("angry", "#ef4444", (3.45, 0.6)),
    ("fear", "#a78bfa", (-2.0, -0.55)), ("disgust", "#84cc16", (1.95, -0.5)),
    ("neutral", "#cbd5e1", (3.5, -0.95)),
)
SWING = math.radians(24)  # how far the camera circles to each side


def build(dark):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene

    body = mat("body", "#3b4256", 0.3, 0.8)
    glass = mat("glass", "#0d1424", 0.12)
    scan = mat("scan", "#00d4a8", 0.4, 0.0, 2.2)
    ink = mat("ink", "#111827", 0.5)
    white = mat("white", "#ffffff", 0.3, 0.0, 0.25)
    red = mat("red", "#ff2d4f", 0.25, 0.0, 0.35)
    ring = mat("ring", "#00d4a8" if dark else "#008c6f", 0.4, 0.0, 0.6 if dark else 0.0)

    # a plain phone: body, screen, camera dot, and a face being scanned. No brand, no logo.
    prism(1.75, 3.3, 0.28, 0.2, (0, 0, -0.1), body)
    prism(1.57, 3.12, 0.2, 0.02, (0, -0.105, -0.1), glass)
    ball((0, -0.125, 1.33), (0.045, 0.01, 0.045), body)
    front = -0.14
    for x in (-1, 1):  # the four corners of the scan frame
        for z in (-1, 1):
            tube([(x * 0.62, front, z * 0.55), (x * 0.62, front, z * 0.85), (x * 0.34, front, z * 0.85)], 0.032, scan)
    face = [(0.43 * math.sin(math.tau * i / 40), front, 0.55 * math.cos(math.tau * i / 40)) for i in range(41)]
    tube(face, 0.02, scan)
    for x in (-0.16, 0.16):
        ball((x, front, 0.12), (0.045, 0.02, 0.045), scan)
    tube([(-0.18 + 0.045 * i, front, -0.24 + 0.09 * ((i - 4) / 4) ** 2) for i in range(9)], 0.024, scan)
    sweep = tube([(-0.62, front - 0.02, 0), (0.62, front - 0.02, 0)], 0.014, scan)

    beat = heart(red)
    beat.location = (0, 0, 2.1)
    rings = []
    for i in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.014, major_segments=128, location=(0, 0, -1.8))
        o = bpy.context.object
        o.data.materials.append(ring)
        rings.append(o)
    heads = [(emotion(name, color, ink, white), pos) for name, color, pos in EMOTIONS]

    for f in range(1, FRAMES + 1):
        t = math.tau * (f - 1) / FRAMES
        p = ((f - 1) % BEAT) / BEAT
        # lub-dub: two quick swells at the start of each beat
        k = 1 + 0.16 * math.exp(-((p - 0.08) / 0.05) ** 2) + 0.09 * math.exp(-((p - 0.3) / 0.06) ** 2)
        beat.scale = (0.46 * k,) * 3
        beat.keyframe_insert("scale", frame=f)
        sweep.location = (0, 0, 0.72 * math.sin(2 * t))
        sweep.keyframe_insert("location", frame=f)
        for i, o in enumerate(rings):  # rings travel outwards and thin away
            q = (((f - 1) / (BEAT * 2)) + i / 3) % 1
            o.scale = (0.5 + q * 1.9, 0.5 + q * 1.9, max(0.05, 1 - q))
            o.keyframe_insert("scale", frame=f)
        for i, (head, (x, z)) in enumerate(heads):
            # whole numbers of bobs per loop, so the last frame runs into the first
            head.location = (x, -0.35, z + 0.13 * math.sin(2 * t + i * 0.9))
            head.rotation_euler = (0, 0.07 * math.sin(t + i), SWING * math.sin(t))  # turns with the camera
            head.keyframe_insert("location", frame=f)
            head.keyframe_insert("rotation_euler", frame=f)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 58
    s.collection.objects.link(cam)
    s.camera = cam
    target = Vector((0, 0, 0.05))
    for f in range(1, FRAMES + 1):  # one small circle per loop, always in front of the phone
        t = math.tau * (f - 1) / FRAMES
        a = SWING * math.sin(t) - math.pi / 2
        cam.location = (math.cos(a) * 15, math.sin(a) * 15, 2.6 + 0.9 * math.cos(t))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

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
    path, mix = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMixShader")
    link(path.outputs["Is Camera Ray"], mix.inputs[0])
    link(fill.outputs[0], mix.inputs[1])
    link(seen.outputs[0], mix.inputs[2])
    link(mix.outputs[0], n["World Output"].inputs[0])

    s.view_settings.view_transform = "Standard"  # keeps the background exactly #000 / #fff
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = 960, 540
    s.render.fps, s.frame_start, s.frame_end = FPS, 1, FRAMES
    return s


stills = []
if "--stills" in args:  # preview chosen frames without rendering the whole loop
    i = args.index("--stills")
    stills, args = [int(x) for x in args[i + 1].split(",")], args[:i]

for theme in args[1:] or ["dark", "light"]:
    s = build(theme == "dark")
    img = s.render.image_settings
    img.file_format = "PNG"
    for f in stills:
        s.frame_set(f)
        s.render.filepath = str(OUT / f"still-{theme}-{f:03}.png")
        bpy.ops.render.render(write_still=True)
    if stills:
        continue
    s.frame_set(3)
    s.render.filepath = str(OUT / f"emotion-poster-{theme}.png")
    bpy.ops.render.render(write_still=True)
    img.media_type = "VIDEO"
    img.file_format = "FFMPEG"
    ff = s.render.ffmpeg
    ff.format, ff.codec, ff.constant_rate_factor, ff.audio_codec = "MPEG4", "H264", "LOW", "NONE"
    s.render.filepath = str(OUT / f"emotion-{theme}.mp4")
    bpy.ops.render.render(animation=True)
    print("built", s.render.filepath)
