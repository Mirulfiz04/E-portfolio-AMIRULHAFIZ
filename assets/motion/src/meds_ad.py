"""Build the MEDS case-study video from the Blender ad with effectcraft-cli (Windows or macOS).

The ad is rendered in Blender (meds_scene.blend + meds_ad_v4.py, 15 s, 1920x1080, 60 fps). EffectCraft
places it in a 1280x720, 30 fps comp on the ad's own background, fades it in and out so the loop has
no jump, and writes a small H.264 file plus the poster that reduced-motion visitors see.
Usage: python -I meds_ad.py <meds_ad_v4.mp4> OUT_DIR [kbps]   (effectcraft-cli on PATH, or EFFECTCRAFT_CLI)
"""
import json, os, subprocess, sys
from pathlib import Path

CLI = os.environ.get("EFFECTCRAFT_CLI", "effectcraft-cli")
SRC, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
PROJ, COMP, DUR, BG = OUT / "meds-ad.ecproj", "MEDS ad", 15, "#100F17"  # BG: the ad's own background


def cli(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"effectcraft-cli {' '.join(args[:3])} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout


PROJ.unlink(missing_ok=True)
cli("exec", "comp.new", json.dumps(dict(name=COMP, width=1280, height=720, frameRate=30, duration=DUR, background=BG)),
    "--empty", "--save-as", str(PROJ))
steps = [
    ("file.import", dict(paths=[str(SRC)])),
    ("layer.addItem", dict(item=SRC.name, time=0)),
    ("prop.set", dict(layer=SRC.name, path="transform/scale", value=[200 / 3, 200 / 3])),  # 1920 -> 1280
]
for t, v in [(0, 0), (0.4, 100), (DUR - 0.4, 100), (DUR, 0)]:  # fade from and to the background
    steps.append(("prop.addKey", dict(layer=SRC.name, path="transform/opacity", time=t, value=v)))
cli("run", str(PROJ), *[x for cid, p in steps for x in (cid, json.dumps(p))], "--save")

# fixed bitrate: EffectCraft 0.26's H.264 encoder ignores --rate-control quality (18 MB at any quality).
# 600 kbps (~1.1 MB) keeps the phone UI text readable; 500 already softens the dark camera preview.
cli("render", str(PROJ), "--comp", COMP, "--out", str(OUT / "meds-ad.mp4"), "--format", "h264",
    "--bitrate", sys.argv[3] if len(sys.argv) > 3 else "600")
cli("render-frame", str(PROJ), "--comp", COMP, "--time", "14.2", "--out", str(OUT / "meds-ad-poster.png"))  # end card, before the fade
print("built", OUT / "meds-ad.mp4")
