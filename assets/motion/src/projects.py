"""One looping motion graphic per portfolio project (effectcraft-cli, macOS).

Same pipeline as build.py: opaque H.264 on pure black (dark) / white (light); the page blends it onto the card.
Usage: python3 -I projects.py OUT_DIR [scene ...]      (run from this folder; needs effectcraft-cli on PATH)
Seven 2D scenes plus two 3D ones (sims, network: classic 3D layers, a point light and a fixed camera).
Every scene loops: whatever is on screen at frame 0 is what the last frame leads back into.
"""
import sys
from build import Comp, THEMES, OUT, QUALITY, fade

W, H, DUR = 1280, 640, 6
WARN, BAD, GOOD = "#f5a623", "#e5484d", "#3fae5a"


def scene(pid, t, p):
    return Comp(OUT / f"{pid}-{t}.ecproj", pid.capitalize(), W, H, DUR, p["bg"])


def node(c, key, label, x, y, p, w=330, h=104, size=34, accent=None, top=False):
    c.shape(f"N {key}", "rounded", x, y, w, h, p["node"], stroke=accent or p["accent"], strokeWidth=3)
    if label:  # top=True puts the label along the top edge so it does not sit on the drawing inside the box
        c.text(f"T {key}", label, x, (y - h / 2 + size * 1.3) if top else (y + size * 0.36), size, p["fg"], mono=True)


def link(c, name, x1, y1, x2, y2, p):
    horiz = y1 == y2
    c.shape(name, "rect", (x1 + x2) / 2, (y1 + y2) / 2, abs(x2 - x1) if horiz else 4, 4 if horiz else abs(y2 - y1),
            p["muted"], fillOpacity=40)


def pulse(c, name, pts, t0, t1, col, d=28):
    """A dot travelling through pts between t0 and t1; invisible outside that window (so the loop point is clean)."""
    c.shape(name, "ellipse", pts[0][0], pts[0][1], d, d, col)
    c.key(name, "transform/opacity", 0, 0, ease=False)
    c.key(name, "transform/opacity", t0, 0, ease=False)
    c.key(name, "transform/opacity", t0 + 0.1, 100, ease=False)
    c.key(name, "transform/opacity", t1 - 0.12, 100, ease=False)
    c.key(name, "transform/opacity", t1 - 0.02, 0, ease=False)
    c.key(name, "transform/opacity", DUR, 0, ease=False)
    for i, (x, y) in enumerate(pts):
        c.key(name, "transform/position", t0 + (t1 - t0) * i / (len(pts) - 1), [x, y, 0], ease=False)


def show(c, name, t0, t1, ramp=0.15):
    """Visible only between t0 and t1."""
    c.key(name, "transform/opacity", 0, 0, ease=False)
    c.key(name, "transform/opacity", t0, 0, ease=False)
    c.key(name, "transform/opacity", t0 + ramp, 100, ease=False)
    c.key(name, "transform/opacity", t1, 100, ease=False)
    c.key(name, "transform/opacity", t1 + ramp, 0, ease=False)
    c.key(name, "transform/opacity", DUR, 0, ease=False)


def slots(c, groups, period=2, ramp=0.15):
    """Crossfade through groups of layers, one per slot; the last hands back to the first at the loop point."""
    n = len(groups)
    for i, names in enumerate(groups):
        t0, t1 = i * period, (i + 1) * period
        keys = [(0, 100 if i == 0 else 0)]
        if i:
            keys += [(t0 - ramp, 0), (t0, 100)]
        keys += [(t1 - ramp, 100), (t1, 0)] if i < n - 1 else [(DUR - ramp, 100), (DUR, 0)]
        if i == 0:
            keys += [(DUR - ramp, 0), (DUR, 100)]
        for name in names:
            for tm, v in keys:
                c.key(name, "transform/opacity", tm, v, ease=False)


def beat(c, name, times, to=130, dur=0.4):
    c.key(name, "transform/scale", 0, [100, 100, 100], ease=False)
    for tm in times:
        c.key(name, "transform/scale", tm, [100, 100, 100])
        c.key(name, "transform/scale", tm + dur * 0.35, [to, to, 100])
        c.key(name, "transform/scale", tm + dur, [100, 100, 100])
    c.key(name, "transform/scale", DUR, [100, 100, 100], ease=False)


def cycle(c, name, texts, times):
    for tx, tm in zip(texts, times):
        c.key(name, "text/sourceText", tm, tx, ease=False)


def conveyor(c, name, y, phase, period=6, x0=-150, x1=W + 150):
    """x runs x0 -> x1 every `period` s; the wrap happens off-screen, so the loop is seamless."""
    pos = lambda tt: x0 + (x1 - x0) * (((tt + phase) % period) / period)
    c.key(name, "transform/position", 0, [pos(0), y, 0], ease=False)
    wrap = (period - phase) % period or period
    while wrap < DUR:
        c.key(name, "transform/position", wrap - 0.001, [x1, y, 0], ease=False)
        c.key(name, "transform/position", wrap, [x0, y, 0], ease=False)
        wrap += period
    end = x1 if (DUR + phase) % period == 0 else pos(DUR)  # a pass that ends exactly at the loop point ends at x1, not back at x0
    c.key(name, "transform/position", DUR, [end, y, 0], ease=False)


# ------------------------------------------------------------------ 2D scenes
def meds(t, p):
    c = scene("meds", t, p)
    node(c, "face", "FACE", 230, 330, p, w=300, h=300, size=38, top=True)
    c.shape("Head", "ellipse", 230, 380, 130, 130, p["muted"], fillOpacity=35)
    c.shape("EyeL", "ellipse", 202, 360, 16, 16, p["fg"])
    c.shape("EyeR", "ellipse", 258, 360, 16, 16, p["fg"])
    c.shape("Mouth", "rounded", 230, 410, 64, 12, p["fg"])
    c.shape("Track", "rect", 230, 380, 180, 170, "#000000", fillOpacity=0, stroke=p["accent"], strokeWidth=5)
    node(c, "hr", "HEART RATE", 640, 190, p, w=330, h=96, size=30, accent=p["accent2"])
    c.shape("Heart", "ellipse", 490, 190, 28, 28, BAD)
    beat(c, "Heart", [i * 0.75 for i in range(8)], to=150)
    node(c, "fuse", "FUSION", 640, 470, p, w=330, h=96, size=34)
    node(c, "out", "", 1070, 330, p, w=330, h=250)
    c.text("Emotion", "Happy", 1070, 330, 46, p["accent"], mono=True)
    c.text("Conf", "92%", 1070, 395, 40, p["muted"], mono=True)
    cycle(c, "Emotion", ["Happy", "Neutral", "Surprised", "Happy"], [0, 2, 4, 5.95])
    cycle(c, "Conf", ["92%", "81%", "74%", "92%"], [0, 2, 4, 5.95])
    for k in range(3):
        b = 2 * k
        pulse(c, f"Pf{k}", [(380, 330), (520, 420), (560, 470)], b + 0.2, b + 0.9, p["accent2"])
        pulse(c, f"Ph{k}", [(640, 238), (640, 422)], b + 0.3, b + 1.0, p["accent2"])
        pulse(c, f"Po{k}", [(805, 470), (940, 400), (1000, 360)], b + 1.0, b + 1.7, p["accent"])
    c.save()
    return c


def ipetro(t, p):
    c = scene("ipetro", t, p)
    node(c, "photo", "PHOTO", 220, 330, p, w=300, h=300, size=38, top=True)
    c.shape("Fault", "rounded", 220, 365, 150, 110, p["muted"], fillOpacity=30)
    c.shape("Mark", "rect", 220, 365, 176, 136, "#000000", fillOpacity=0, stroke=BAD, strokeWidth=5)
    c.text("Finding", "Crack", 220, 462, 30, BAD, mono=True)
    for L in ("Mark", "Finding"):
        show(c, L, 0.8, 5.5)
    node(c, "report", "REPORT", 640, 330, p, w=300, h=300, size=38, top=True)
    for i in range(4):
        c.shape(f"Line {i}", "rect", 640, 340 + i * 36, 190 - (i % 2) * 50, 10, p["muted"], fillOpacity=55)
    groups = []
    for i, (txt, col) in enumerate((("DRAFT", p["muted"]), ("SUBMITTED", WARN), ("APPROVED", p["accent"]))):
        c.shape(f"Chip {i}", "rounded", 1060, 330, 380, 120, p["node"], stroke=col, strokeWidth=4)
        c.text(f"ChipT {i}", txt, 1060, 345, 42, col, mono=True)
        groups.append([f"Chip {i}", f"ChipT {i}"])
    slots(c, groups)
    pulse(c, "P1", [(375, 330), (490, 330)], 1.2, 1.9, p["accent2"])
    pulse(c, "P2", [(795, 330), (860, 330)], 2.2, 2.8, p["accent2"])
    c.save()
    return c


def suptulang(t, p):
    c = scene("suptulang", t, p)
    c.shape("QR", "rounded", 200, 330, 280, 280, p["fg"])
    c.shape("QRin", "rect", 200, 330, 250, 250, p["bg"])
    for i, (dx, dy) in enumerate(((-70, -70), (70, -70), (-70, 70), (0, 0), (60, 20), (-30, 60), (20, -30), (80, 60))):
        s = 46 if i < 3 else 30
        c.shape(f"Q{i}", "rect", 200 + dx, 330 + dy, s, s, p["fg"])
    c.shape("Scan", "rect", 200, 215, 290, 6, p["accent"])
    for k in range(2):
        c.key("Scan", "transform/position", 3 * k, [200, 215, 0], ease=False)
        c.key("Scan", "transform/position", 3 * k + 1.2, [200, 445, 0], ease=False)
        c.key("Scan", "transform/position", 3 * k + 1.25, [200, 215, 0], ease=False)
    c.key("Scan", "transform/position", DUR, [200, 215, 0], ease=False)
    node(c, "menu", "ORDER", 610, 330, p, w=250, h=250, size=36, top=True)
    c.text("Item", "#12", 610, 385, 56, p["accent"], mono=True)
    node(c, "kitchen", "KITCHEN", 960, 225, p, w=330, h=100, size=34, accent=WARN)
    node(c, "staff", "STAFF", 960, 435, p, w=330, h=100, size=34)
    c.shape("Paid", "rounded", 1200, 435, 120, 56, p["accent"])  # beside the STAFF box, not over its edge
    c.text("PaidT", "PAID", 1200, 447, 30, p["ink"], mono=True)
    for L in ("Paid", "PaidT"):
        show(c, L, 4.2, 5.6)
    pulse(c, "P1", [(310, 330), (485, 330)], 1.3, 2.0, p["accent2"])
    pulse(c, "P2", [(735, 310), (800, 225)], 2.2, 2.9, WARN)
    pulse(c, "P3", [(735, 350), (800, 435)], 3.4, 4.1, p["accent2"])
    c.save()
    return c


def nanadash(t, p):
    c = scene("nanadash", t, p)
    c.shape("Phone", "rounded", 260, 330, 250, 500, p["node"], stroke=p["accent"], strokeWidth=4)
    for i, col in enumerate((p["accent"], p["accent2"])):
        c.shape(f"Prod {i}", "rounded", 260, 240 + i * 130, 190, 100, col, fillOpacity=55)
        beat(c, f"Prod {i}", [1.0 + 1.2 * i], to=112, dur=0.5)
    c.text("Cart", "CART 0", 260, 490, 32, p["fg"], mono=True)
    cycle(c, "Cart", ["CART 0", "CART 1", "CART 2", "CART 0"], [0, 1.2, 2.4, 5.95])
    node(c, "shop", "SHOP", 620, 340, p, w=220, h=100, size=34)
    node(c, "you", "YOU", 1090, 340, p, w=220, h=100, size=34, accent=p["accent2"])
    c.shape("Road", "rect", 855, 340, 250, 6, p["muted"], fillOpacity=40)
    c.shape("Van", "rounded", 740, 340, 64, 40, WARN)
    for tm, x in ((0, 740), (3.0, 740), (5.4, 975), (5.45, 740), (DUR, 740)):
        c.key("Van", "transform/position", tm, [x, 340, 0], ease=(tm == 5.4))
    c.text("Status", "PREPARING", 855, 470, 36, p["muted"], mono=True)
    cycle(c, "Status", ["PREPARING", "DELIVERING", "PREPARING"], [0, 3.0, 5.45])
    c.save()
    return c


def clinic(t, p):
    c = scene("clinic", t, p)
    node(c, "pat", "PATIENT", 215, 240, p, w=320, h=96, size=32, accent=p["accent2"])
    node(c, "srv", "SERVER", 640, 240, p, w=300, h=96, size=34)
    node(c, "doc", "DOCTOR", 1065, 240, p, w=320, h=96, size=32, accent=p["accent2"])
    node(c, "db", "MySQL", 640, 480, p, w=300, h=96, size=34, accent=WARN)
    link(c, "L1", 375, 240, 490, 240, p)
    link(c, "L2", 790, 240, 905, 240, p)
    link(c, "L3", 640, 288, 640, 432, p)
    c.text("Slot", "09:00 FREE", 215, 420, 38, p["muted"], mono=True)
    cycle(c, "Slot", ["09:00 FREE", "09:00 BOOKED", "09:00 FREE"], [0, 2.6, 5.7])
    c.text("Slot2", "09:00 -", 1065, 420, 38, p["muted"], mono=True)
    cycle(c, "Slot2", ["09:00 -", "09:00 NEW", "09:00 -"], [0, 3.6, 5.7])
    pulse(c, "P1", [(375, 240), (490, 240)], 0.8, 1.4, p["accent2"])
    pulse(c, "P2", [(640, 288), (640, 432)], 1.5, 2.1, WARN)
    pulse(c, "P3", [(640, 432), (640, 288)], 2.2, 2.8, WARN)
    pulse(c, "P4", [(490, 240), (375, 240)], 2.8, 3.4, p["accent"])
    pulse(c, "P5", [(790, 240), (905, 240)], 3.4, 4.0, p["accent"])
    c.save()
    return c


def farmintel(t, p):
    c = scene("farmintel", t, p)
    node(c, "photo", "PHOTO", 215, 330, p, w=300, h=300, size=38, top=True)
    c.shape("Fruit", "ellipse", 215, 385, 150, 150, GOOD)
    c.shape("Rot", "ellipse", 215, 385, 150, 150, "#6b4a2b")
    c.shape("Spot", "ellipse", 245, 360, 46, 46, "#2d1d10")
    for L in ("Rot", "Spot"):
        for tm, v in ((0, 0), (2.9, 0), (3.0, 100), (5.85, 100), (5.95, 0)):
            c.key(L, "transform/opacity", tm, v, ease=False)
    layers = ((560, 3), (680, 4), (800, 3))  # a tiny CNN: columns of neurons that light up left to right
    for i, (x, n) in enumerate(layers):
        for j in range(n):
            name = f"Neuron {i}{j}"
            c.shape(name, "ellipse", x, 330 + (j - (n - 1) / 2) * 80, 44, 44, p["accent2"], fillOpacity=45)
            beat(c, name, [3 * k + 0.7 + i * 0.35 for k in range(2)], to=135, dur=0.45)
    node(c, "out", "", 1070, 330, p, w=330, h=300)
    c.text("Label", "HEALTHY", 1070, 322, 44, GOOD, mono=True)
    c.text("Conf", "94%", 1070, 400, 46, p["muted"], mono=True)
    cycle(c, "Label", ["HEALTHY", "ROTTEN", "HEALTHY"], [0, 3.0, 5.95])
    cycle(c, "Conf", ["94%", "87%", "94%"], [0, 3.0, 5.95])
    pulse(c, "P1", [(370, 330), (520, 330)], 0.4, 1.0, p["accent2"])
    pulse(c, "P2", [(840, 330), (900, 330)], 1.8, 2.3, p["accent"])
    pulse(c, "P3", [(370, 330), (520, 330)], 3.4, 4.0, p["accent2"])
    pulse(c, "P4", [(840, 330), (900, 330)], 4.8, 5.3, BAD)
    c.save()
    return c


def events(t, p):
    c = scene("events", t, p)
    c.shape("Ticket", "rounded", 235, 320, 300, 160, p["accent"])
    c.shape("NotchL", "ellipse", 85, 320, 44, 44, p["bg"])
    c.shape("NotchR", "ellipse", 385, 320, 44, 44, p["bg"])
    c.text("TicketT", "TICKET", 235, 335, 46, p["ink"], mono=True, fauxBold=True)
    c.text("Sold", "SOLD 0", 235, 470, 40, p["fg"], mono=True)
    cycle(c, "Sold", ["SOLD 0", "SOLD 12", "SOLD 31", "SOLD 58", "SOLD 0"], [0, 1.2, 2.4, 3.6, 5.95])
    base = 500
    c.shape("Axis", "rect", 800, base + 4, 560, 5, p["muted"], fillOpacity=60)
    for i, hgt in enumerate((90, 150, 200, 270, 330)):
        x, n, t0 = 600 + i * 100, f"Bar {i}", 0.6 + i * 0.55
        c.shape(n, "rect", x, base - hgt / 2, 64, hgt, p["accent"] if i % 2 == 0 else p["accent2"])
        for tm, s in ((0, 0), (t0, 0), (t0 + 0.7, 100), (5.3, 100), (5.9, 0)):  # grow from the axis: scale + shift together
            c.key(n, "transform/scale", tm, [100, s, 100])
            c.key(n, "transform/position", tm, [x, base - hgt * s / 200, 0])
    c.save()
    return c


# ------------------------------------------------------------------ 3D scenes
def cube3d(c, name, x, y, z, size, col, tilt=(-28, 38, 0)):
    c.add("layer.new3dPrimitive", kind="cube", name=name, width=size, height=size, depth=size, position=[x, y, z],
          baseColor=col, metallic=0.1, roughness=0.55)
    c.add("prop.set", layer=name, path="transform/orientation", value=list(tilt))


def stage3d(c):
    c.add("layer.newLight", kind="Point", name="Key", position=[300, 40, -700], intensity=130)
    c.add("layer.newLight", kind="Ambient", name="Fill", intensity=45)
    c.add("layer.newCamera", type="twoNode", name="Cam", preset="50mm", position=[W / 2, H / 2, -1400], poi=[W / 2, H / 2, 0])


def spin(c, name, tilt):
    c.key(name, "transform/orientation", 0, list(tilt), ease=False)
    c.key(name, "transform/orientation", DUR, [tilt[0], tilt[1] + 360, tilt[2]], ease=False)  # one full turn: seamless


def sims(t, p):
    c = scene("sims", t, p)
    c.shape("Belt", "rounded", 640, 470, 1100, 18, p["muted"], fillOpacity=50)
    c.shape("Beam", "rect", 640, 345, 6, 250, BAD, fillOpacity=80)
    c.text("Stock", "STOCK 48", 250, 150, 48, p["fg"], mono=True)
    cycle(c, "Stock", ["STOCK 48", "STOCK 47", "STOCK 46", "STOCK 45", "STOCK 48"], [0, 1.7, 3.7, 5.7, 5.95])
    c.text("Alert", "LOW STOCK > ORDER", 930, 150, 38, WARN, mono=True)
    show(c, "Alert", 4.9, 5.7)
    stage3d(c)
    for i, (phase, col) in enumerate(((0, p["accent"]), (2, p["accent2"]), (4, p["accent"]))):  # boxes ride past the scanner
        n = f"Box {i}"
        cube3d(c, n, 0, 390, 0, 130, col)
        conveyor(c, n, 390, phase)
        spin(c, n, (-28, 38, 0))
    c.save()
    return c


def network(t, p):
    c = scene("network", t, p)
    stage3d(c)
    sites = {"HQ": (640, 300, 0, 190, p["accent"]), "A": (260, 420, 120, 120, p["accent2"]), "B": (1020, 420, 120, 120, p["accent2"])}
    for k, (x, y, z, s, col) in sites.items():
        cube3d(c, f"Site {k}", x, y, z, s, col, tilt=(-20, 30, 0))
        spin(c, f"Site {k}", (-20, 30, 0))
    c.text("TH", "HEAD OFFICE", 640, 105, 38, p["fg"], mono=True)
    c.text("TA", "BRANCH 1", 260, 565, 34, p["muted"], mono=True)
    c.text("TB", "BRANCH 2", 1020, 565, 34, p["muted"], mono=True)
    for name, cx, ang in (("WanA", 450, -17.5), ("WanB", 830, 17.5)):  # WAN links, drawn over the cubes
        c.shape(name, "rect", cx, 360, 400, 5, p["muted"], fillOpacity=50)
        c.add("prop.set", layer=name, path="transform/rotation", value=ang)
    pulse(c, "P1", [(260, 420), (640, 300)], 0.4, 1.4, p["accent"], d=30)
    pulse(c, "P2", [(640, 300), (1020, 420)], 1.6, 2.6, p["accent2"], d=30)
    pulse(c, "P3", [(1020, 420), (640, 300)], 3.2, 4.2, p["accent"], d=30)
    pulse(c, "P4", [(640, 300), (260, 420)], 4.4, 5.4, p["accent2"], d=30)
    c.save()
    return c


JOBS = {"meds": meds, "ipetro": ipetro, "suptulang": suptulang, "nanadash": nanadash, "clinic": clinic,
        "sims": sims, "network": network, "farmintel": farmintel, "events": events}
if __name__ == "__main__":
    only = sys.argv[2:] or list(JOBS)
    for t, p in THEMES.items():
        for pid in only:
            # sharp 2D line art wants constant quality; the smooth, spinning 3D boxes balloon under it, so cap their bitrate
            JOBS[pid](t, p).render(OUT / f"proj-{pid}-{t}.mp4", ["--bitrate", "450"] if pid == "sims" else QUALITY(86))
            print("built", pid, t)
