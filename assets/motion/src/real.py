"""Realistic project visuals (effectcraft-cli, macOS): the real screenshots of the apps on lit, floating 3D devices.

Same pipeline as build.py / projects.py: opaque H.264 on pure black (dark) / white (light), blended onto the card.
Usage: python3 real.py OUT_DIR [scene ...]      (run from this folder; needs effectcraft-cli on PATH)

ipetro, nanadash, farmintel, suptulang, events and meds show your actual screenshots (assets/) inside a bezel,
in perspective, slowly rocking, with a soft glow under them and drifting colour behind. clinic is a 3D server room.
sims and network are the 3D scenes from projects.py. Every scene loops: the last frame leads back into the first.
"""
import json
import subprocess
import sys
from pathlib import Path
from build import THEMES, OUT, cli
import projects as P

ASSETS = Path(__file__).resolve().parents[2]  # assets/


def size_of(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)], capture_output=True, text=True).stdout.split()
    return int(out[out.index("pixelWidth:") + 1]), int(out[out.index("pixelHeight:") + 1])


def devices(pid, t, p, specs, accent=None):
    """specs: [dict(shot, x, y, z, w, yaw, pad, sway)] -- each screenshot is scaled to w px wide and framed by a dark bezel."""
    c = P.scene(pid, t, p)
    item = 2  # item 1 is the composition; imports follow it in order
    layers = []
    for i, s in enumerate(specs):
        path = ASSETS / s["shot"]
        iw, ih = size_of(path)
        cli("exec", "file.import", json.dumps({"paths": [str(path)]}), str(c.path), "--save")
        k = s["w"] / iw
        pad = s.get("pad", 26)
        bw, bh = iw * k + pad, ih * k + pad
        name, bez = path.name, f"Bez{i}"
        P.glow(c, f"Gl{i}", "ellipse", s["x"], s["y"] + bh / 2 + 36, bw * 0.85, 52, accent or p["accent"], op=50, blur=45)
        c.shape(bez, "rounded", s["x"], s["y"], bw, bh, "#0e1117", stroke="#343c4e", strokeWidth=3)
        c.add("layer.addItem", item=item)
        item += 1
        c.add("layer.setSwitch", layers=[bez, name], switch="threeD", value=True)
        c.add("prop.set", layer=bez, path="transform/position", value=[s["x"], s["y"], s["z"]])
        c.add("prop.set", layer=name, path="transform/position", value=[s["x"], s["y"], s["z"] - 5])
        c.add("prop.set", layer=name, path="transform/scale", value=[k * 100, k * 100, 100])
        c.add("prop.set", layer=name, path="materialOptions/acceptsLights", value=False)  # keep the screenshot's real colours
        layers.append(([bez, name], s["yaw"], s.get("sway", 7)))
    P.stage3d(c)
    for names, yaw, sway in layers:  # slow rock around the vertical axis: parallax that still loops
        for tm, a in ((0, 0), (1.5, sway), (3, 0), (4.5, -sway), (6, 0)):
            for n in names:
                c.key(n, "transform/orientation", tm, [0, yaw + a, 0])
    c.save()
    return c


def ipetro(t, p):
    return devices("ipetro", t, p, [dict(shot="project1.jpg", x=640, y=315, z=0, w=700, yaw=-18)])


def nanadash(t, p):
    return devices("nanadash", t, p, [dict(shot="project2.jpg", x=640, y=315, z=0, w=700, yaw=18)], accent=P.WARN)


def farmintel(t, p):
    return devices("farmintel", t, p, [dict(shot="project3.jpg", x=640, y=315, z=0, w=640, yaw=-16)], accent=p["accent2"])


def suptulang(t, p):
    return devices("suptulang", t, p, [dict(shot="project-suptulang.jpg", x=640, y=315, z=0, w=700, yaw=16)])


def events(t, p):
    return devices("events", t, p, [dict(shot="project4.png", x=640, y=300, z=0, w=800, yaw=-12, pad=22)])


def meds(t, p):
    return devices("meds", t, p, [
        dict(shot="proof/meds-emotion-analytics.png", x=380, y=335, z=90, w=170, yaw=26, pad=16, sway=5),
        dict(shot="proof/meds-session-details.png", x=900, y=335, z=90, w=170, yaw=-26, pad=16, sway=5),
        dict(shot="proof/meds-insights.png", x=640, y=320, z=0, w=190, yaw=0, pad=16, sway=6),  # last = on top
    ])


def clinic(t, p):
    """A 3D server room: three rack units, a database drum, two screens, glowing packets between them."""
    c = P.scene("clinic", t, p)
    P.stage3d(c)
    for i in range(3):
        P.cube3d(c, f"Rack{i}", 640, 235 + i * 76, 0, 170, 60, 130, p["accent"] if i != 1 else p["accent2"], (-14, 28, 0))
        P.sway(c, f"Rack{i}", (-14, 28, 0), amp=8)
    c.add("layer.new3dPrimitive", kind="cylinder", name="Db", radius=62, height=80, position=[640, 500, 0], baseColor=P.WARN, metallic=0.2, roughness=0.5)
    c.add("prop.set", layer="Db", path="transform/orientation", value=[-18, 0, 0])
    P.cube3d(c, "Patient", 240, 340, 40, 250, 170, 14, p["accent2"], (-6, 30, 0))
    P.sway(c, "Patient", (-6, 30, 0), amp=8)
    P.cube3d(c, "Doctor", 1040, 340, 40, 250, 170, 14, p["accent"], (-6, -30, 0))
    P.sway(c, "Doctor", (-6, -30, 0), amp=8)
    c.text("PatT", "PATIENT", 240, 510, 22, p["fg"], mono=True, fauxBold=True)
    c.text("DocT", "DOCTOR", 1040, 510, 22, p["fg"], mono=True, fauxBold=True)
    c.text("SrvT", "SERVER", 640, 112, 22, p["fg"], mono=True, fauxBold=True)
    P.packet(c, "P1", [(340, 340), (560, 300)], 0.8, 1.6, p["accent2"])
    P.packet(c, "P2", [(640, 330), (640, 480)], 1.8, 2.6, P.WARN)
    P.packet(c, "P3", [(640, 480), (640, 330)], 2.8, 3.6, P.WARN)
    P.packet(c, "P4", [(720, 300), (940, 340)], 3.8, 4.7, p["accent"])
    c.save()
    return c


JOBS = {"meds": meds, "ipetro": ipetro, "suptulang": suptulang, "nanadash": nanadash, "clinic": clinic,
        "sims": P.sims, "network": P.network, "farmintel": farmintel, "events": events}
if __name__ == "__main__":
    only = sys.argv[2:] or list(JOBS)
    for t, p in THEMES.items():
        p = dict(p, theme=t)
        for pid in only:
            JOBS[pid](t, p).render(OUT / f"proj-{pid}-{t}.mp4", ["--bitrate", "650"])
            print("built", pid, t)
