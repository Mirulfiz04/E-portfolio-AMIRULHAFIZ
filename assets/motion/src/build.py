"""Build the portfolio motion videos with effectcraft-cli (macOS).

Videos are opaque H.264 on pure black (dark theme) or pure white (light theme); the page blends them
with mix-blend-mode screen / multiply, so the background drops out and they play on every browser.
Usage: python3 -I build.py OUT_DIR [entrance|meds|hero ...]   (needs effectcraft-cli on PATH)

entrance  terminal boot sequence: whoami -> stack --list -> git push -> deployed
meds      MEDS data-flow loop (sensor -> app -> TFLite -> Supabase -> Edge Functions -> Claude API)
hero      data packets travelling along a faint grid, with two soft glows
"""
import json, subprocess, sys
from pathlib import Path

OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)

THEMES = {
    "dark": dict(bg="#000000", fg="#e9edf3", accent="#00d4a8", accent2="#7c8cff", muted="#9aa4b2",
                 ink="#0b0d12", node="#141a26", orb=35, grid=16),
    "light": dict(bg="#ffffff", fg="#121722", accent="#008c6f", accent2="#4b5bd6", muted="#566070",
                  ink="#ffffff", node="#e6e9f2", orb=22, grid=14),
}
MONO = "JetBrains Mono"
FPS = 30


def cli(*args):
    r = subprocess.run(["effectcraft-cli", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"effectcraft-cli {' '.join(args[:3])} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout


class Comp:
    def __init__(self, path, name, w, h, dur, bg):
        self.path, self.name, self.cmds, self.eased = str(path), name, [], []
        Path(self.path).unlink(missing_ok=True)
        cli("exec", "comp.new", json.dumps(dict(name=name, width=w, height=h, frameRate=FPS, duration=dur,
                                                  background=bg)), "--empty", "--save-as", self.path)

    def add(self, cid, **p):
        self.cmds += [cid, json.dumps(p)]

    def text(self, name, text, x, y, size, fill, mono=False, **kw):
        if mono:
            kw["font"] = MONO
        self.add("layer.newText", text=text, name=name, size=size, fill=fill, position=[x, y], **kw)

    def shape(self, name, kind, x, y, w, h, fill, **kw):
        self.add("layer.newShape", kind=kind, name=name, size=[w, h], fill=fill, position=[x, y], **kw)

    def key(self, layer, path, t, v, ease=True):
        self.add("prop.addKey", layer=layer, path=path, time=round(t, 4), value=v)
        if ease:
            self.eased.append(dict(layer=layer, path=path, time=round(t, 4)))

    def save(self):
        if self.eased:
            self.add("keys.select", keys=self.eased)
            self.add("keys.easyEase", which="both")
        cli("run", self.path, *self.cmds, "--save")

    def render(self, out, rate):
        cli("render", self.path, "--comp", self.name, "--out", str(out), "--format", "h264", *rate)


def fade(c, layer, t0, t1, a=0, b=100):
    c.key(layer, "transform/opacity", t0, a, ease=False)
    c.key(layer, "transform/opacity", t1, b, ease=False)


def typed(c, layer, text, t0, t1):
    """Typewriter: step the text one character at a time with a trailing cursor, then drop the cursor."""
    fade(c, layer, max(t0 - 0.03, 0), t0)
    n = len(text)
    for i in range(n + 1):
        c.key(layer, "text/sourceText", t0 + (t1 - t0) * i / n, text[:i] + "_", ease=False)
    c.key(layer, "text/sourceText", t1 + 0.18, text, ease=False)


def entrance(t, p):
    c = Comp(OUT / f"entrance-{t}.ecproj", "Entrance", 1280, 720, 4.6, p["bg"])
    c.shape("Window", "rounded", 640, 360, 960, 470, p["node"], stroke=p["muted"], strokeWidth=2)
    for i, col in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        c.shape(f"Dot {i}", "ellipse", 190 + i * 34, 150, 16, 16, col)
    c.text("Title", "amirul@portfolio:~", 300, 158, 20, p["muted"], mono=True, justify="left")
    X, S = 175, 62
    lines = [  # name, text, y, size, fill
        ("L1", "$ whoami", 245, 34, p["fg"]),
        ("L2", "Amirul Hafiz  ·  Full-Stack Developer", 245 + S, 34, p["accent"]),
        ("L3", "$ stack --list", 245 + 2 * S, 34, p["fg"]),
        ("L4", "Laravel · React · Flutter · Supabase · TFLite", 245 + 3 * S, 28, p["muted"]),
        ("L5", "$ git push origin main", 245 + 4 * S, 34, p["fg"]),
        ("L6", "[ok] deployed to production", 245 + 5 * S, 34, p["accent2"]),
    ]
    for name, text, y, size, fill in lines:
        c.text(name, text, X, y, size, fill, mono=True, justify="left")
    c.key("Window", "transform/scale", 0, [94, 94, 100])
    c.key("Window", "transform/scale", 0.4, [100, 100, 100])
    for L in ["Window", "Title"] + [f"Dot {i}" for i in range(3)]:
        fade(c, L, 0, 0.3)
    typed(c, "L1", "$ whoami", 0.5, 1.1)
    typed(c, "L3", "$ stack --list", 1.8, 2.5)
    typed(c, "L5", "$ git push origin main", 3.0, 3.9)
    for L, t0 in (("L2", 1.3), ("L4", 2.7), ("L6", 4.05)):  # command output pops in
        fade(c, L, t0, t0 + 0.18)
    c.save()
    return c


def meds(t, p):
    c = Comp(OUT / f"meds-{t}.ecproj", "Meds", 1280, 720, 6, p["bg"])
    NW, NH = 330, 104
    nodes = dict(sensor=("ESP32 + MAX30102", 215, 360), app=("Flutter app", 640, 360),
                 tflite=("On-device TFLite", 640, 130), supa=("Supabase", 1065, 360),
                 edge=("Edge Functions", 1065, 590), claude=("Claude API", 640, 590))
    legs = [("sensor", "app"), ("app", "tflite"), ("app", "supa"), ("supa", "edge"), ("edge", "claude"),
            ("claude", "app")]
    seen = set()
    for a, b in legs:  # connectors under the nodes
        (_, ax, ay), (_, bx, by) = nodes[a], nodes[b]
        key = frozenset((a, b))
        if key in seen:
            continue
        seen.add(key)
        horiz = ay == by
        c.shape(f"Link {a}-{b}", "rect", (ax + bx) / 2, (ay + by) / 2,
                abs(bx - ax) if horiz else 4, 4 if horiz else abs(by - ay), p["muted"], fillOpacity=40)
    for k, (label, x, y) in nodes.items():
        c.shape(f"Node {k}", "rounded", x, y, NW, NH, p["node"], stroke=p["accent"], strokeWidth=3)
        c.text(f"Label {k}", label, x, y + 12, 30, p["fg"], mono=True)
    for i, (a, b) in enumerate(legs):
        t0, t1 = float(i), float(i + 1)
        (_, ax, ay), (_, bx, by) = nodes[a], nodes[b]
        n = f"Pulse {i}"
        c.shape(n, "ellipse", ax, ay, 30, 30, p["accent2"])
        c.key(n, "transform/opacity", t0, 0, ease=False)
        c.key(n, "transform/opacity", t0 + 0.12, 100, ease=False)
        c.key(n, "transform/opacity", t1 - 0.2, 100, ease=False)
        c.key(n, "transform/opacity", t1 - 0.05, 0, ease=False)  # gone before the loop point
        c.key(n, "transform/position", t0, [ax, ay, 0])
        c.key(n, "transform/position", t1, [bx, by, 0])
    c.save()
    return c


def hero(t, p):
    W, H, D = 640, 360, 8
    c = Comp(OUT / f"hero-{t}.ecproj", "Hero", W, H, D, p["bg"])
    rows = [40, 85, 130, 175, 220, 265, 310]
    for k in range(9):  # faint grid
        c.shape(f"V{k}", "rect", 80 * k, H / 2, 1.5, H, p["muted"], fillOpacity=p["grid"])
    for k, y in enumerate(rows):
        c.shape(f"H{k}", "rect", W / 2, y, W, 1.5, p["muted"], fillOpacity=p["grid"])
    for n, col, d, a, b in (("Orb a", p["accent"], 360, [170, 190], [250, 150]),
                            ("Orb b", p["accent2"], 320, [470, 90], [400, 240])):
        c.shape(n, "ellipse", a[0], a[1], d, d, col, fillOpacity=p["orb"])
        c.key(n, "transform/position", 0, [*a, 0])
        c.key(n, "transform/position", D / 2, [*b, 0])
        c.key(n, "transform/position", D, [*a, 0])  # same as frame 0: seamless loop
        c.add("effect.apply", effect="Gaussian Blur", layers=[n])
        c.add("prop.set", layer=n, path="effects/#1/blurriness", value=90)
    # data packets: one per grid row; periods 4 s or 8 s divide the loop, phases are whole frames,
    # and the wrap happens off-screen, so frame 0 == frame 8 s
    X0, X1 = -90, W + 90
    spec = [(4, 0.0), (8, 1.0), (4, 2.0), (8, 5.0), (4, 1.0), (8, 3.0), (4, 3.0)]
    for k, ((P, phase), y) in enumerate(zip(spec, rows)):
        n = f"Packet {k}"
        w = 70 if P == 4 else 44
        c.shape(n, "rect", X0, y, w, 3.5, p["accent"] if k % 2 == 0 else p["accent2"])
        pos = lambda tt: X0 + (X1 - X0) * (((tt + phase) % P) / P)
        c.key(n, "transform/position", 0, [pos(0), y, 0], ease=False)
        wrap = (P - phase) % P or P
        while wrap < D:
            c.key(n, "transform/position", wrap - 0.001, [X1, y, 0], ease=False)
            c.key(n, "transform/position", wrap, [X0, y, 0], ease=False)
            wrap += P
        end = X1 if (D + phase) % P == 0 else pos(D)  # a pass ending exactly at the loop point ends off-screen right, not back at the start
        c.key(n, "transform/position", D, [end, y, 0], ease=False)
    c.save()
    return c


QUALITY = lambda q: ["--rate-control", "quality", "--video-quality", str(q)]
# Sharp text/line art needs constant quality (a low fixed bitrate smears frame 0, which shows on every loop);
# the blurred hero gradients balloon at constant quality, so a fixed 250 kbps is both small and clean there.
JOBS = {"entrance": (entrance, QUALITY(85)), "meds": (meds, QUALITY(90)), "hero": (hero, ["--bitrate", "250"])}
if __name__ == "__main__":
    only = sys.argv[2:] or list(JOBS)
    for t, p in THEMES.items():
        for name in only:
            fn, rate = JOBS[name]
            c = fn(t, p)
            c.render(OUT / f"{name}-{t}.mp4", rate)
            print("built", name, t)
