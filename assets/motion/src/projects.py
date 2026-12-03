"""One looping motion graphic per portfolio project (effectcraft-cli, macOS), v2: softer and more like real apps.

Same pipeline as build.py: opaque H.264 on pure black (dark) / white (light); the page blends it onto the card.
Usage: python3 projects.py OUT_DIR [scene ...]      (run from this folder; needs effectcraft-cli on PATH)

What makes it less mechanical than v1: everything eases (nothing moves linearly), data dots carry a glow and a trail,
whole cards float gently, soft colour glows sit behind cards and in the background, and each scene is drawn as the
app, device or window it is about (phone, browser, kitchen screen, server rack, ticket, dashboard) instead of grey boxes.
Seven 2D scenes plus two 3D ones (sims, network: classic 3D layers, a point light, a fixed camera).
Every scene loops: the last frame leads back into the first.
"""
import math
import sys
from build import Comp, THEMES, OUT, QUALITY, fade

W, H, DUR = 1280, 640, 6
WARN, BAD, GOOD = "#f5a623", "#e5484d", "#3fae5a"
SCREEN = {"dark": "#0d1118", "light": "#f3f5fa"}


# ------------------------------------------------------------------ building blocks
def scene(pid, t, p):
    c = Comp(OUT / f"{pid}-{t}.ecproj", pid.capitalize(), W, H, DUR, p["bg"])
    backdrop(c, p)
    return c


def glow(c, name, kind, x, y, w, h, col, op=30, blur=60):
    c.shape(name, kind, x, y, w, h, col, fillOpacity=op)
    c.add("effect.apply", effect="Gaussian Blur", layers=[name])
    c.add("prop.set", layer=name, path="effects/#1/blurriness", value=blur)


def backdrop(c, p):
    """Two big soft colour glows drifting slowly behind everything: depth instead of a flat ground."""
    for n, col, x, y, d, dx, dy in (("Bg1", p["accent"], 300, 220, 430, 70, 40), ("Bg2", p["accent2"], 990, 430, 470, -80, -30)):
        glow(c, n, "ellipse", x, y, d, d, col, op=p["orb"], blur=120)
        for tm, ox, oy in ((0, 0, 0), (3, dx, dy), (6, 0, 0)):
            c.key(n, "transform/position", tm, [x + ox, y + oy, 0])


class Group:
    """Layers that float together: every member gets the same idle bob, so a card and its contents stay in one piece."""

    def __init__(self, c, p):
        self.c, self.p, self.items = c, p, []

    def shape(self, name, kind, x, y, w, h, fill, **kw):
        self.c.shape(name, kind, x, y, w, h, fill, **kw)
        self.items.append((name, x, y))

    def text(self, name, text, x, y, size, fill, **kw):
        self.c.text(name, text, x, y, size, fill, **kw)
        self.items.append((name, x, y))

    def card(self, key, x, y, w, h, accent=None, glow_op=None):
        col = accent or self.p["accent"]
        glow(self.c, f"{key} glow", "rounded", x, y + 10, w * 0.9, h * 0.9, col, op=glow_op or self.p["orb"] * 0.9, blur=45)
        self.items.append((f"{key} glow", x, y + 10))
        self.shape(f"{key} base", "rounded", x, y, w, h, self.p["node"], stroke=col, strokeWidth=2)
        self.shape(f"{key} strip", "rect", x, y - h / 2 + 5, w - 30, 5, col)

    def line(self, name, x, y, w, op=45, h=10):
        self.shape(name, "rounded", x, y, w, h, self.p["muted"], fillOpacity=op)

    def float(self, amp=6):
        amp = min(amp, 3)  # overlays drawn outside the group (scan lines, marks) stay put, so keep the drift small enough to hide that
        for name, x, y in self.items:
            for tm, dy in ((0, 0), (1.5, -amp), (3, 0), (4.5, -amp), (6, 0)):
                self.c.key(name, "transform/position", tm, [x, y + dy, 0])


def phone(g, key, x, y, w=210, h=380, accent=None):
    g.shape(f"{key} body", "rounded", x, y, w, h, g.p["node"], stroke=accent or g.p["accent"], strokeWidth=3)
    g.shape(f"{key} screen", "rounded", x, y + 8, w - 24, h - 44, SCREEN[g.p["theme"]])
    g.shape(f"{key} notch", "rounded", x, y - h / 2 + 14, 54, 9, g.p["bg"], fillOpacity=70)


def window(g, key, x, y, w, h, title=None, accent=None):
    g.card(key, x, y, w, h, accent)
    for i, col in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        g.shape(f"{key} dot{i}", "ellipse", x - w / 2 + 24 + i * 20, y - h / 2 + 28, 11, 11, col)
    if title:
        g.text(f"{key} title", title, x + 10, y - h / 2 + 33, 20, g.p["muted"], mono=True)


def eq(g, key, x, y, col, n=9, gap=20, bw=9, hmax=60):
    """A row of bars that rise and fall like a pulse trace; they scale about their centre, so no position keys."""
    for i in range(n):
        name = f"{key}{i}"
        g.c.shape(name, "rounded", x + (i - (n - 1) / 2) * gap, y, bw, hmax, col)
        for k in range(9):
            s = 25 + 75 * abs(math.sin((k % 8) * 0.85 + i * 0.65))
            g.c.key(name, "transform/scale", k * 0.75, [100, s, 100])


def packet(c, key, pts, t0, t1, col):
    """A data dot with a soft halo and a two-dot trail, eased between waypoints, invisible outside t0..t1 (clean loop point)."""
    for nm, d, op, delay in ((key, 24, 100, 0), (key + " halo", 56, 26, 0), (key + " t1", 17, 55, 0.07), (key + " t2", 11, 30, 0.14)):
        a, b = t0 + delay, t1 + delay
        c.shape(nm, "ellipse", pts[0][0], pts[0][1], d, d, col, fillOpacity=op)
        for tm, v in ((0, 0), (a, 0), (a + 0.1, 100), (b - 0.14, 100), (b - 0.02, 0), (DUR, 0)):
            c.key(nm, "transform/opacity", tm, v, ease=False)
        for i, (x, y) in enumerate(pts):
            c.key(nm, "transform/position", a + (b - a) * i / (len(pts) - 1), [x, y, 0])


def window_of(c, name, t0, t1, ramp=0.18):
    """Visible only between t0 and t1."""
    for tm, v in ((0, 0), (t0, 0), (t0 + ramp, 100), (t1, 100), (t1 + ramp, 0), (DUR, 0)):
        c.key(name, "transform/opacity", tm, v, ease=False)


def pop(c, name, t0, big=118, dur=0.5):
    c.key(name, "transform/scale", 0, [0, 0, 100], ease=False)
    c.key(name, "transform/scale", t0, [0, 0, 100], ease=False)
    c.key(name, "transform/scale", t0 + dur * 0.55, [big, big, 100])
    c.key(name, "transform/scale", t0 + dur, [100, 100, 100])
    c.key(name, "transform/scale", DUR, [100, 100, 100], ease=False)


def press(c, name, t0):
    c.key(name, "transform/scale", 0, [100, 100, 100], ease=False)
    for tm, s in ((t0, 100), (t0 + 0.12, 90), (t0 + 0.3, 105), (t0 + 0.5, 100)):
        c.key(name, "transform/scale", tm, [s, s, 100])
    c.key(name, "transform/scale", DUR, [100, 100, 100], ease=False)


def breathe(c, name, times, to=125, dur=0.5):
    c.key(name, "transform/scale", 0, [100, 100, 100], ease=False)
    for tm in times:
        c.key(name, "transform/scale", tm, [100, 100, 100])
        c.key(name, "transform/scale", tm + dur * 0.4, [to, to, 100])
        c.key(name, "transform/scale", tm + dur, [100, 100, 100])
    c.key(name, "transform/scale", DUR, [100, 100, 100], ease=False)


def cycle(c, name, texts, times):
    for tx, tm in zip(texts, times):
        c.key(name, "text/sourceText", tm, tx, ease=False)


def slots(c, groups, period=2, ramp=0.18):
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


def meter(g, key, x, y, w, fills, col):
    """A progress bar: muted track plus a fill that grows from the left. fills = [(time, percent), ...], first == last."""
    g.c.shape(f"{key} track", "rounded", x, y, w, 12, g.p["muted"], fillOpacity=30)
    g.c.shape(f"{key} fill", "rounded", x, y, w, 12, col)
    for tm, pc in fills:
        g.c.key(f"{key} fill", "transform/scale", tm, [pc, 100, 100])
        g.c.key(f"{key} fill", "transform/position", tm, [x - w / 2 + w * pc / 200, y, 0])


# ------------------------------------------------------------------ 2D scenes
def meds(t, p):
    c = scene("meds", t, p)
    g = Group(c, p)
    phone(g, "Ph", 235, 330, 210, 380)
    g.shape("Head", "ellipse", 235, 335, 100, 100, p["muted"], fillOpacity=40)
    g.shape("EyeL", "ellipse", 216, 322, 12, 12, p["fg"])
    g.shape("EyeR", "ellipse", 254, 322, 12, 12, p["fg"])
    g.shape("Smile", "rounded", 235, 352, 38, 8, p["fg"])
    c.shape("Frame", "rect", 235, 338, 134, 150, "#000000", fillOpacity=0, stroke=p["accent"], strokeWidth=4)
    c.shape("Scan", "rounded", 235, 270, 134, 4, p["accent"])
    for k in range(2):
        for tm, y in ((3 * k, 272), (3 * k + 1.4, 404), (3 * k + 1.5, 404), (3 * k + 2.9, 272)):
            c.key("Scan", "transform/position", tm, [235, y, 0])
    g.text("FaceLbl", "FACE  92%", 235, 468, 22, p["accent"], mono=True)
    g.float(5)

    g2 = Group(c, p)
    g2.card("Hr", 640, 215, 300, 140, accent=p["accent2"])
    g2.text("HrT", "Heart rate", 515, 190, 24, p["fg"], justify="left", fauxBold=True)
    g2.text("Bpm", "78 bpm", 722, 190, 22, p["accent2"], mono=True)
    cycle(c, "Bpm", ["78 bpm", "81 bpm", "86 bpm", "78 bpm"], [0, 2, 4, 5.95])
    eq(g2, "Eq", 640, 245, p["accent2"], n=11, gap=22, hmax=56)
    g2.float(6)

    g3 = Group(c, p)
    g3.shape("Orb glow", "ellipse", 640, 440, 150, 150, p["accent"], fillOpacity=p["orb"] * 1.2)
    c.add("effect.apply", effect="Gaussian Blur", layers=["Orb glow"])
    c.add("prop.set", layer="Orb glow", path="effects/#1/blurriness", value=35)
    for i in range(2):
        c.shape(f"Ring{i}", "ellipse", 640, 440, 128, 128, "#000000", fillOpacity=0, stroke=p["accent"], strokeWidth=3)
        for tm, s, o in ((0, 100, 0), (i * 1.0, 100, 70), (i * 1.0 + 1.6, 150, 0), (DUR, 100, 0)):
            c.key(f"Ring{i}", "transform/scale", tm, [s, s, 100])
            c.key(f"Ring{i}", "transform/opacity", tm, o, ease=False)
    g3.shape("Orb", "ellipse", 640, 440, 96, 96, p["accent"])
    g3.text("OrbT", "FUSION", 640, 452, 22, p["ink"], mono=True, fauxBold=True)

    g4 = Group(c, p)
    g4.card("Out", 1040, 330, 290, 270)
    g4.text("OutT", "Emotion", 925, 262, 24, p["fg"], justify="left", fauxBold=True)
    g4.text("Emo", "Happy", 1040, 345, 52, p["accent"], fauxBold=True)
    cycle(c, "Emo", ["Happy", "Neutral", "Surprised", "Happy"], [0, 2, 4, 5.95])
    meter(g4, "Conf", 1040, 420, 220, [(0, 92), (2, 81), (4, 74), (5.95, 92)], p["accent"])
    g4.float(5)

    for k in range(3):
        b = 2 * k
        packet(c, f"Pa{k}", [(340, 330), (480, 400), (570, 440)], b + 0.1, b + 1.0, p["accent2"])
        packet(c, f"Pb{k}", [(640, 290), (640, 385)], b + 0.3, b + 1.0, p["accent2"])
        packet(c, f"Pc{k}", [(705, 440), (840, 400), (895, 372)], b + 1.0, b + 1.8, p["accent"])
    c.save()
    return c


def ipetro(t, p):
    c = scene("ipetro", t, p)
    g = Group(c, p)
    window(g, "Win", 340, 330, 470, 330, "inspection.photo")
    g.shape("Photo", "rounded", 305, 345, 280, 200, p["muted"], fillOpacity=22)
    g.shape("Pipe", "rounded", 305, 360, 250, 46, p["muted"], fillOpacity=55)
    g.shape("Crack", "rect", 320, 360, 40, 3, BAD)
    c.add("prop.set", layer="Crack", path="transform/rotation", value=-28)
    for i in range(3):
        g.line(f"Side{i}", 507, 300 + i * 34, 80 - i * 14)
    g.float(5)

    c.shape("Mark", "rect", 320, 360, 86, 64, "#000000", fillOpacity=0, stroke=BAD, strokeWidth=4)
    c.shape("Find", "rounded", 320, 305, 96, 32, BAD)
    c.text("FindT", "Crack", 320, 316, 20, "#ffffff", mono=True, fauxBold=True)
    for L in ("Mark", "Find", "FindT"):
        window_of(c, L, 0.9, 5.4)
    pop(c, "Mark", 0.9)

    g2 = Group(c, p)
    g2.card("Rep", 730, 330, 240, 330)
    g2.text("RepT", "Report", 625, 232, 26, p["fg"], justify="left", fauxBold=True)
    g2.shape("RepImg", "rounded", 730, 290, 200, 80, p["muted"], fillOpacity=30)
    for i in range(3):
        g2.line(f"RepL{i}", 730, 360 + i * 26, 200 - (i % 2) * 60)
    chips = []
    for i, (txt, col) in enumerate((("DRAFT", p["muted"]), ("SUBMITTED", WARN), ("APPROVED", p["accent"]))):
        c.shape(f"Chip{i}", "rounded", 730, 460, 160, 40, p["node"], stroke=col, strokeWidth=3)
        c.text(f"ChipT{i}", txt, 730, 472, 20, col, mono=True, fauxBold=True)
        chips.append([f"Chip{i}", f"ChipT{i}"])
    slots(c, chips)
    g2.float(5)

    g3 = Group(c, p)
    g3.card("Rev", 1050, 330, 230, 300, accent=p["accent2"])
    g3.text("RevT", "Reviewer", 950, 232, 24, p["fg"], justify="left", fauxBold=True)
    g3.shape("Face", "ellipse", 1050, 310, 66, 66, p["muted"], fillOpacity=55)
    g3.shape("Body", "ellipse", 1050, 385, 112, 62, p["muted"], fillOpacity=45)
    g3.float(5)
    c.shape("Ok", "ellipse", 1100, 270, 46, 46, p["accent"])
    c.text("OkT", "OK", 1100, 280, 20, p["ink"], mono=True, fauxBold=True)
    for L in ("Ok", "OkT"):
        pop(c, L, 4.2, big=135)

    packet(c, "P1", [(470, 345), (600, 340)], 1.4, 2.2, p["accent2"])
    packet(c, "P2", [(850, 330), (930, 330)], 3.2, 3.9, p["accent2"])
    c.save()
    return c


def suptulang(t, p):
    c = scene("suptulang", t, p)
    g = Group(c, p)
    phone(g, "Ph", 235, 330, 190, 380)
    g.shape("Qr", "rounded", 235, 330, 124, 124, p["fg"])
    g.shape("QrIn", "rect", 235, 330, 106, 106, SCREEN[t])
    for i, (dx, dy) in enumerate(((-30, -30), (30, -30), (-30, 30), (0, 0), (26, 10), (-12, 26))):
        s = 28 if i < 3 else 16
        g.shape(f"Q{i}", "rect", 235 + dx, 330 + dy, s, s, p["fg"])
    c.shape("Scan", "rounded", 235, 275, 130, 4, p["accent"])
    for k in range(2):
        for tm, y in ((3 * k, 277), (3 * k + 1.3, 385), (3 * k + 1.4, 385), (3 * k + 2.9, 277)):
            c.key("Scan", "transform/position", tm, [235, y, 0])
    g.text("QrLbl", "SCAN TABLE 7", 235, 450, 18, p["accent"], mono=True)
    g.float(5)

    g2 = Group(c, p)
    g2.card("Menu", 560, 330, 250, 330)
    g2.text("MenuT", "Menu", 450, 232, 26, p["fg"], justify="left", fauxBold=True)
    for i, col in enumerate((WARN, p["accent"], p["accent2"])):
        g2.shape(f"Dish{i}", "rounded", 482, 285 + i * 52, 40, 40, col, fillOpacity=70)
        g2.line(f"DishL{i}", 570, 280 + i * 52, 110)
        g2.line(f"DishP{i}", 548, 298 + i * 52, 60, op=30, h=8)
    g2.shape("Order", "rounded", 560, 450, 190, 44, p["accent"])
    g2.text("OrderT", "ORDER  #12", 560, 462, 20, p["ink"], mono=True, fauxBold=True)
    g2.float(5)
    press(c, "Order", 2.3)

    g3 = Group(c, p)
    window(g3, "Kit", 930, 250, 320, 190, "kitchen", accent=WARN)
    g3.shape("K11", "rounded", 850, 262, 120, 52, p["muted"], fillOpacity=35)
    g3.text("K11T", "#11", 850, 274, 24, p["fg"], mono=True)
    g3.float(5)
    c.shape("K12", "rounded", 990, 262, 120, 52, WARN)
    c.text("K12T", "#12", 990, 274, 24, p["ink"], mono=True, fauxBold=True)
    for L in ("K12", "K12T"):
        window_of(c, L, 3.0, 5.6)
        pop(c, L, 3.0, big=125)

    g4 = Group(c, p)
    window(g4, "Stf", 930, 470, 320, 150, "staff", accent=p["accent2"])
    g4.line("StfL", 890, 478, 150)
    g4.float(5)
    c.shape("Paid", "rounded", 1040, 480, 110, 44, p["accent"])
    c.text("PaidT", "PAID", 1040, 492, 22, p["ink"], mono=True, fauxBold=True)
    for L in ("Paid", "PaidT"):
        window_of(c, L, 4.4, 5.7)
        pop(c, L, 4.4, big=125)

    packet(c, "P1", [(335, 330), (440, 330)], 1.3, 2.0, p["accent2"])
    packet(c, "P2", [(690, 320), (800, 255)], 2.5, 3.2, WARN)
    packet(c, "P3", [(690, 350), (800, 460)], 3.6, 4.3, p["accent2"])
    c.save()
    return c


def nanadash(t, p):
    c = scene("nanadash", t, p)
    g = Group(c, p)
    phone(g, "Ph", 300, 330, 210, 390)
    g.line("Hdr", 300, 200, 110)
    for i, col in enumerate((p["accent"], p["accent2"])):
        g.shape(f"Tile{i}", "rounded", 300, 265 + i * 100, 150, 84, col, fillOpacity=55)
        g.shape(f"Add{i}", "ellipse", 355, 290 + i * 100, 26, 26, col)
        breathe(c, f"Add{i}", [1.0 + 1.3 * i], to=135, dur=0.5)
        breathe(c, f"Tile{i}", [1.0 + 1.3 * i], to=106, dur=0.5)
    g.shape("Cart", "ellipse", 380, 192, 34, 34, WARN)
    g.text("CartN", "0", 380, 202, 20, p["ink"], mono=True, fauxBold=True)
    cycle(c, "CartN", ["0", "1", "2", "0"], [0, 1.3, 2.6, 5.95])
    g.shape("Btn", "rounded", 300, 475, 150, 36, p["accent"])
    g.text("BtnT", "CHECKOUT", 300, 486, 18, p["ink"], mono=True, fauxBold=True)
    g.float(5)

    g2 = Group(c, p)
    g2.card("Map", 810, 330, 500, 330, accent=p["accent2"])
    for i in range(3):
        g2.shape(f"MapH{i}", "rect", 810, 240 + i * 90, 460, 2, p["muted"], fillOpacity=25)
        g2.shape(f"MapV{i}", "rect", 660 + i * 150, 330, 2, 290, p["muted"], fillOpacity=25)
    ang = math.degrees(math.atan2(-140, 320))
    for i in range(8):
        g2.shape(f"Dash{i}", "rounded", 650 + (i + 0.5) * 40, 420 - (i + 0.5) * 17.5, 22, 5, p["muted"], fillOpacity=70)
        c.add("prop.set", layer=f"Dash{i}", path="transform/rotation", value=ang)
    g2.shape("ShopPin", "ellipse", 650, 420, 38, 38, p["accent"])
    g2.text("ShopT", "SHOP", 650, 465, 20, p["fg"], mono=True)
    g2.shape("HomePin", "ellipse", 970, 280, 38, 38, p["accent2"])
    g2.text("HomeT", "YOU", 970, 325, 20, p["fg"], mono=True)
    g2.text("Status", "PREPARING", 810, 205, 22, p["muted"], mono=True)
    cycle(c, "Status", ["PREPARING", "ON THE WAY", "PREPARING"], [0, 2.9, 5.5])
    g2.float(4)
    c.shape("Van", "rounded", 650, 420, 58, 34, WARN)
    c.add("prop.set", layer="Van", path="transform/rotation", value=ang)
    for tm, x, y, ez in ((0, 650, 420, False), (2.9, 650, 420, False), (5.3, 970, 280, True), (5.35, 650, 420, False), (DUR, 650, 420, False)):
        c.key("Van", "transform/position", tm, [x, y, 0], ease=ez)
    c.save()
    return c


def clinic(t, p):
    c = scene("clinic", t, p)
    g = Group(c, p)
    window(g, "Pat", 250, 330, 320, 300, "patient.app")
    g.text("PatT", "Book a visit", 110, 262, 24, p["fg"], justify="left", fauxBold=True)
    g.line("PatL", 215, 305, 150)
    for i in range(3):
        g.shape(f"Slot{i}", "rounded", 160 + i * 90, 368, 76, 40, p["muted"], fillOpacity=35)
        g.text(f"SlotT{i}", ("09:00", "10:00", "11:00")[i], 160 + i * 90, 380, 18, p["fg"], mono=True)
    g.shape("Book", "rounded", 250, 440, 160, 40, p["accent"])
    g.text("BookT", "BOOK", 250, 452, 20, p["ink"], mono=True, fauxBold=True)
    g.float(5)
    press(c, "Book", 0.7)

    g2 = Group(c, p)
    for i in range(3):
        g2.card(f"Rack{i}", 640, 225 + i * 66, 150, 52, accent=p["accent"] if i != 1 else p["accent2"], glow_op=p["orb"] * 0.5)
        g2.shape(f"Led{i}", "ellipse", 590, 225 + i * 66, 10, 10, GOOD)
        for tm, v in ((0, 100 if i != 1 else 30), (1.5, 30 if i != 1 else 100), (3, 100 if i != 1 else 30), (4.5, 30 if i != 1 else 100), (DUR, 100 if i != 1 else 30)):
            c.key(f"Led{i}", "transform/opacity", tm, v, ease=False)
    g2.text("SrvT", "API", 640, 435, 22, p["fg"], mono=True, fauxBold=True)
    g2.float(4)
    g3 = Group(c, p)
    g3.card("Db", 640, 520, 130, 70, accent=WARN, glow_op=p["orb"] * 0.5)
    g3.text("DbT", "MySQL", 640, 536, 20, p["fg"], mono=True)

    g4 = Group(c, p)
    window(g4, "Doc", 1030, 330, 320, 300, "doctor.app")
    g4.text("DocT", "Today", 890, 262, 24, p["fg"], justify="left", fauxBold=True)
    for r in range(3):
        for k in range(4):
            g4.shape(f"Cal{r}{k}", "rounded", 920 + k * 64, 320 + r * 50, 52, 36, p["muted"], fillOpacity=28)
    g4.float(5)
    c.shape("New", "rounded", 1048, 370, 52, 36, p["accent"])
    c.text("NewT", "NEW", 1048, 381, 16, p["ink"], mono=True, fauxBold=True)
    for L in ("New", "NewT"):
        window_of(c, L, 4.0, 5.6)
        pop(c, L, 4.0, big=130)
    c.shape("Done", "rounded", 250, 372, 76, 40, p["accent"])
    c.text("DoneT", "BOOKED", 250, 384, 17, p["ink"], mono=True, fauxBold=True)
    for L in ("Done", "DoneT"):
        window_of(c, L, 2.4, 5.4)
        pop(c, L, 2.4, big=125)

    packet(c, "P1", [(340, 440), (520, 340), (600, 300)], 1.2, 2.0, p["accent2"])
    packet(c, "P2", [(640, 340), (640, 490)], 2.1, 2.7, WARN)
    packet(c, "P3", [(640, 490), (640, 340)], 2.8, 3.4, WARN)
    packet(c, "P4", [(700, 300), (840, 330), (940, 360)], 3.3, 4.1, p["accent"])
    c.save()
    return c


def farmintel(t, p):
    c = scene("farmintel", t, p)
    g = Group(c, p)
    g.card("Ph", 240, 330, 250, 320)
    g.text("PhT", "Photo", 130, 232, 26, p["fg"], justify="left", fauxBold=True)
    g.float(5)
    c.shape("Apple", "ellipse", 240, 355, 130, 118, GOOD)
    c.shape("Shine", "ellipse", 212, 330, 26, 40, "#ffffff", fillOpacity=35)
    c.shape("Stem", "rounded", 240, 292, 8, 26, "#6b4a2b")
    c.shape("Leaf", "ellipse", 266, 292, 34, 16, GOOD)
    c.shape("Rot", "ellipse", 240, 355, 130, 118, "#6b4a2b")
    c.shape("Spot1", "ellipse", 262, 335, 34, 34, "#2d1d10")
    c.shape("Spot2", "ellipse", 222, 378, 22, 22, "#2d1d10")
    for L in ("Rot", "Spot1", "Spot2"):
        for tm, v in ((0, 0), (2.8, 0), (3.1, 100), (5.7, 100), (5.95, 0)):
            c.key(L, "transform/opacity", tm, v, ease=False)
    c.shape("Frame", "rect", 240, 350, 172, 170, "#000000", fillOpacity=0, stroke=p["accent"], strokeWidth=3)
    breathe(c, "Frame", [0.2, 3.2], to=106, dur=0.7)

    layers = ((470, 3), (610, 4), (750, 3))
    pos = {(i, j): (x, 330 + (j - (n - 1) / 2) * 78) for i, (x, n) in enumerate(layers) for j in range(n)}
    for i in range(2):  # connections first, so the neurons sit on top
        for j in range(layers[i][1]):
            for k in range(layers[i + 1][1]):
                (x1, y1), (x2, y2) = pos[(i, j)], pos[(i + 1, k)]
                nm = f"Wire{i}{j}{k}"
                c.shape(nm, "rect", (x1 + x2) / 2, (y1 + y2) / 2, math.hypot(x2 - x1, y2 - y1), 2, p["muted"], fillOpacity=32)
                c.add("prop.set", layer=nm, path="transform/rotation", value=math.degrees(math.atan2(y2 - y1, x2 - x1)))
    for (i, j), (x, y) in pos.items():
        nm = f"Neuron{i}{j}"
        c.shape(nm, "ellipse", x, y, 40, 40, p["accent2"], fillOpacity=55)
        breathe(c, nm, [3 * k + 0.6 + i * 0.4 for k in range(2)], to=140, dur=0.55)

    g2 = Group(c, p)
    g2.card("Out", 1040, 330, 290, 300)
    g2.text("OutT", "Result", 925, 252, 26, p["fg"], justify="left", fauxBold=True)
    g2.text("Good", "HEALTHY", 1040, 340, 44, GOOD, fauxBold=True)
    g2.text("Bad", "ROTTEN", 1040, 340, 44, BAD, fauxBold=True)
    slots(c, [["Good"], ["Bad"]], period=3)
    meter(g2, "Conf", 1040, 410, 220, [(0, 94), (3, 87), (5.95, 94)], p["accent2"])  # neutral: confidence is not good or bad
    g2.float(5)
    c.save()
    return c


def events(t, p):
    c = scene("events", t, p)
    g = Group(c, p)
    g.shape("Glow", "rounded", 235, 320, 250, 130, p["accent"], fillOpacity=p["orb"] * 0.8)
    c.add("effect.apply", effect="Gaussian Blur", layers=["Glow"])
    c.add("prop.set", layer="Glow", path="effects/#1/blurriness", value=40)
    g.shape("Ticket", "rounded", 235, 310, 270, 150, p["accent"])
    g.shape("NotchL", "ellipse", 100, 310, 40, 40, p["bg"])
    g.shape("NotchR", "ellipse", 370, 310, 40, 40, p["bg"])
    for i in range(6):
        g.shape(f"Perf{i}", "ellipse", 285, 262 + i * 19, 7, 7, p["bg"], fillOpacity=55)
    g.text("TkT", "ADMIT", 205, 303, 34, p["ink"], mono=True, fauxBold=True)
    g.text("TkS", "ONE", 190, 340, 24, p["ink"], mono=True)
    g.shape("Pill", "rounded", 235, 440, 200, 44, p["node"], stroke=p["accent"], strokeWidth=2)
    g.text("Sold", "SOLD  0", 235, 452, 24, p["fg"], mono=True, fauxBold=True)
    cycle(c, "Sold", ["SOLD  0", "SOLD  12", "SOLD  31", "SOLD  58", "SOLD  0"], [0, 1.2, 2.4, 3.6, 5.95])
    g.float(6)
    press(c, "Ticket", 1.1)

    g2 = Group(c, p)
    g2.card("Dash", 840, 330, 520, 340, accent=p["accent2"])
    g2.text("DashT", "Ticket sales", 600, 215, 26, p["fg"], justify="left", fauxBold=True)
    base = 480
    g2.shape("Axis", "rect", 840, base + 6, 440, 3, p["muted"], fillOpacity=50)
    g2.float(5)
    for i, hgt in enumerate((60, 110, 150, 200, 250)):
        x, n, t0 = 680 + i * 80, f"Bar{i}", 0.6 + i * 0.5
        c.shape(n, "rounded", x, base - hgt / 2, 48, hgt, p["accent"] if i % 2 == 0 else p["accent2"])
        for tm, s in ((0, 0), (t0, 0), (t0 + 0.7, 100), (5.3, 100), (5.9, 0)):
            c.key(n, "transform/scale", tm, [100, s, 100])
            c.key(n, "transform/position", tm, [x, base - hgt * s / 200, 0])
    c.save()
    return c


# ------------------------------------------------------------------ 3D scenes
def cube3d(c, name, x, y, z, w, h, d, col, tilt):
    c.add("layer.new3dPrimitive", kind="cube", name=name, width=w, height=h, depth=d, position=[x, y, z],
          baseColor=col, metallic=0.15, roughness=0.5)
    c.add("prop.set", layer=name, path="transform/orientation", value=list(tilt))


def stage3d(c):
    c.add("layer.newLight", kind="Point", name="Key", position=[300, 40, -700], intensity=130)
    c.add("layer.newLight", kind="Ambient", name="Fill", intensity=45)
    c.add("layer.newCamera", type="twoNode", name="Cam", preset="50mm", position=[W / 2, H / 2, -1400], poi=[W / 2, H / 2, 0])


def sway(c, name, tilt, amp=14):
    """A slow rock back and forth instead of a full spin: calmer, and still loops."""
    for tm, dy in ((0, 0), (1.5, amp), (3, 0), (4.5, -amp), (6, 0)):
        c.key(name, "transform/orientation", tm, [tilt[0], tilt[1] + dy, tilt[2]])


def conveyor(c, name, y, phase, period=6, x0=-150, x1=W + 150):
    pos = lambda tt: x0 + (x1 - x0) * (((tt + phase) % period) / period)
    c.key(name, "transform/position", 0, [pos(0), y, 0], ease=False)
    wrap = (period - phase) % period or period
    while wrap < DUR:
        c.key(name, "transform/position", wrap - 0.001, [x1, y, 0], ease=False)
        c.key(name, "transform/position", wrap, [x0, y, 0], ease=False)
        wrap += period
    end = x1 if (DUR + phase) % period == 0 else pos(DUR)
    c.key(name, "transform/position", DUR, [end, y, 0], ease=False)


def sims(t, p):
    c = scene("sims", t, p)
    g = Group(c, p)
    g.card("Stk", 250, 190, 320, 120)
    g.text("StkT", "Stock", 110, 165, 22, p["muted"], justify="left", mono=True)
    g.text("StkN", "48", 305, 210, 56, p["fg"], fauxBold=True)
    cycle(c, "StkN", ["48", "47", "46", "45", "48"], [0, 1.7, 3.7, 5.7, 5.95])
    g.float(5)
    c.shape("Belt", "rounded", 640, 480, 1100, 20, p["muted"], fillOpacity=45)
    for i in range(14):
        c.shape(f"Roll{i}", "ellipse", 140 + i * 78, 492, 8, 8, p["muted"], fillOpacity=60)
    c.shape("PostL", "rounded", 610, 400, 10, 150, p["accent"], fillOpacity=70)
    c.shape("PostR", "rounded", 670, 400, 10, 150, p["accent"], fillOpacity=70)
    c.shape("Beam", "rect", 640, 400, 4, 150, BAD, fillOpacity=85)
    g2 = Group(c, p)
    g2.shape("Alert", "rounded", 960, 190, 330, 56, WARN)
    g2.text("AlertT", "LOW STOCK > ORDER", 960, 201, 24, p["ink"], mono=True, fauxBold=True)
    for L in ("Alert", "AlertT"):
        window_of(c, L, 4.8, 5.7)
        pop(c, L, 4.8, big=108)
    stage3d(c)
    for i, (phase, col) in enumerate(((0, p["accent"]), (2, p["accent2"]), (4, p["accent"]))):
        n = f"Box{i}"
        cube3d(c, n, 0, 410, 0, 118, 118, 118, col, (-26, 36, 0))
        conveyor(c, n, 410, phase)
        sway(c, n, (-26, 36, 0))
    c.save()
    return c


def network(t, p):
    c = scene("network", t, p)
    sites = {"HQ": (640, 345, 0, 150, 230, 150, p["accent"]), "A": (265, 430, 110, 100, 150, 100, p["accent2"]), "B": (1015, 430, 110, 100, 150, 100, p["accent2"])}
    for k, (x, y, z, w, h, d, col) in sites.items():
        glow(c, f"Pad{k}", "ellipse", x, y + h / 2 + 18, w * 1.5, 40, "#000000" if t == "dark" else p["fg"], op=40, blur=25)
    for name, cx, ang in (("WanA", 452, -17.5), ("WanB", 828, 17.5)):
        c.shape(name, "rect", cx, 385, 400, 4, p["muted"], fillOpacity=45)
        c.add("prop.set", layer=name, path="transform/rotation", value=ang)
    stage3d(c)
    for k, (x, y, z, w, h, d, col) in sites.items():
        cube3d(c, f"Site{k}", x, y, z, w, h, d, col, (-12, 32, 0))
        sway(c, f"Site{k}", (-12, 32, 0), amp=10)
    for k, label, (x, y) in (("HQ", "HEAD OFFICE", (640, 150)), ("A", "BRANCH 1", (265, 545)), ("B", "BRANCH 2", (1015, 545))):
        c.shape(f"Tag{k}", "rounded", x, y, 190 if k == "HQ" else 150, 40, p["node"], stroke=p["accent"] if k == "HQ" else p["accent2"], strokeWidth=2)
        c.text(f"TagT{k}", label, x, y + 8, 18, p["fg"], mono=True, fauxBold=True)
    packet(c, "P1", [(285, 425), (640, 345)], 0.4, 1.5, p["accent"])
    packet(c, "P2", [(640, 345), (995, 425)], 1.7, 2.8, p["accent2"])
    packet(c, "P3", [(995, 425), (640, 345)], 3.2, 4.3, p["accent"])
    packet(c, "P4", [(640, 345), (285, 425)], 4.5, 5.55, p["accent2"])
    c.save()
    return c


JOBS = {"meds": meds, "ipetro": ipetro, "suptulang": suptulang, "nanadash": nanadash, "clinic": clinic,
        "sims": sims, "network": network, "farmintel": farmintel, "events": events}
if __name__ == "__main__":
    only = sys.argv[2:] or list(JOBS)
    for t, p in THEMES.items():
        p = dict(p, theme=t)
        for pid in only:
            # the soft glows balloon a constant-quality encode (about 5 MB a scene), so every scene gets a bitrate cap instead
            JOBS[pid](t, p).render(OUT / f"proj-{pid}-{t}.mp4", ["--bitrate", "650"])
            print("built", pid, t)
