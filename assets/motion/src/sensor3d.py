"""3D loop for the MEDS case study: ESP32 + MAX30102, a beating heart and pulse rings, camera orbiting.

Pure black (dark theme) or pure white (light theme) background, so the page's screen / multiply blend
drops it out, like the other loops. Writes sensor-<theme>.mp4 and sensor-poster-<theme>.png.
Usage: blender -b -P sensor3d.py -- OUT_DIR [dark|light ...]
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


def build(dark):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene

    pcb = mat("pcb", "#0f766e", 0.45)
    metal = mat("metal", "#8b93a3", 0.5, 1.0)
    chip = mat("chip", "#1b1f2a", 0.3, 0.4)
    gold = mat("gold", "#e0b155", 0.3, 1.0)
    red = mat("red", "#ff2d4f", 0.25, 0.0, 0.35)
    led = mat("led", "#ff3030", 0.3, 0.0, 6.0)
    ring = mat("ring", "#00d4a8" if dark else "#008c6f", 0.4, 0.0, 0.6 if dark else 0.0)

    # ESP32 dev board: PCB, radio shield, antenna trace, USB socket, two pin rows
    box((3.6, 1.7, 0.14), (-0.55, 0, -1.25), pcb)
    box((1.25, 1.15, 0.22), (-1.15, 0, -1.07), metal)
    for i in range(4):
        box((0.06, 0.85, 0.03), (-2.2 + i * 0.12, 0, -1.17), gold, 0.005)
    box((0.45, 0.6, 0.22), (1.15, 0, -1.07), metal)
    box((0.35, 0.35, 0.1), (0.05, 0.3, -1.13), chip, 0.02)
    for i in range(15):
        for y in (-0.76, 0.76):
            box((0.09, 0.09, 0.34), (-2.15 + i * 0.228, y, -1.3), gold, 0.01)
    # MAX30102 breakout with its glowing LED, and three jumper wires back to the board
    box((0.95, 1.0, 0.12), (2.15, 0, -1.25), mat("breakout", "#6d28d9", 0.45))
    box((0.34, 0.5, 0.1), (2.15, 0, -1.15), chip, 0.02)
    lamp = box((0.13, 0.13, 0.07), (2.15, 0, -1.08), led, 0.02)
    for i, color in enumerate(("#ef4444", "#facc15", "#3b82f6")):
        y = -0.3 + i * 0.3
        cu = bpy.data.curves.new("wire", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 0.035
        sp = cu.splines.new("BEZIER")
        pts = [(1.0, y * 1.8, -1.15), (1.55, y * 1.3, -0.65 - i * 0.08), (1.85, y, -1.17)]
        sp.bezier_points.add(2)
        for p, co in zip(sp.bezier_points, pts):
            p.co, p.handle_left_type, p.handle_right_type = co, "AUTO", "AUTO"
        cu.materials.append(mat("wire%d" % i, color, 0.4))
        s.collection.objects.link(bpy.data.objects.new("wire", cu))

    beat = heart(red)
    beat.location = (0, 0, 0.45)
    rings = []
    for i in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.014, major_segments=128, location=(0, 0, -0.55))
        o = bpy.context.object
        o.data.materials.append(ring)
        rings.append(o)

    for f in range(1, FRAMES + 1):
        p = ((f - 1) % BEAT) / BEAT
        # lub-dub: two quick swells at the start of each beat
        k = 1 + 0.16 * math.exp(-((p - 0.08) / 0.05) ** 2) + 0.09 * math.exp(-((p - 0.3) / 0.06) ** 2)
        beat.scale = (0.92 * k,) * 3
        beat.keyframe_insert("scale", frame=f)
        lamp.scale = (1, 1, 1 if p < 0.4 else 0.35)
        lamp.keyframe_insert("scale", frame=f)
        for i, o in enumerate(rings):  # rings travel outwards and thin away
            q = (((f - 1) / (BEAT * 2)) + i / 3) % 1
            o.scale = (0.5 + q * 2.6, 0.5 + q * 2.6, max(0.05, 1 - q))
            o.keyframe_insert("scale", frame=f)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 58
    s.collection.objects.link(cam)
    s.camera = cam
    target = Vector((0, 0, -0.3))
    for f in range(1, FRAMES + 1):  # one full orbit per loop
        a = math.tau * (f - 1) / FRAMES - math.pi / 2
        cam.location = (math.cos(a) * 10.5, math.sin(a) * 10.5, 3.6)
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


for theme in args[1:] or ["dark", "light"]:
    s = build(theme == "dark")
    img = s.render.image_settings
    img.file_format = "PNG"
    s.frame_set(3)
    s.render.filepath = str(OUT / f"sensor-poster-{theme}.png")
    bpy.ops.render.render(write_still=True)
    img.media_type = "VIDEO"
    img.file_format = "FFMPEG"
    ff = s.render.ffmpeg
    ff.format, ff.codec, ff.constant_rate_factor, ff.audio_codec = "MPEG4", "H264", "LOW", "NONE"
    s.render.filepath = str(OUT / f"sensor-{theme}.mp4")
    bpy.ops.render.render(animation=True)
    print("built", s.render.filepath)
