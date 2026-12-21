"""Draws the concept pictures with the manual's renderer (docs/manual/tools/scene.py: its colours
by name prefix, brand materials, outlines and lights), at one fixed scale so concepts compare.

    uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy \
        python render.py <step dir> <picture dir> a b c

Per concept: <id>-front.png, -side.png, -top.png, -rear.png, -pose.png; then concepts.png."""
import os
import sys

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "manual", "tools")
sys.path.insert(0, TOOLS)
import scene  # noqa: E402
import step2mesh  # noqa: E402

# the concepts' printed parts: colour by prefix, ahead of the manual's own list
PREFIX = [("wh_", "print_white"), ("or_", "print_orange"), ("rd_", "print_red"), ("bk_", "print_black"),
          ("tp_", "tpu_black"), ("ye_", "print_yellow"), ("ib_", "print_iceblue")]
scene.COLORS[:0] = PREFIX
GHOST = {"zz_scan": ("#78C4E0", 0.35), "zz_fov": ("#F95B16", 0.16), "zz_block": ("#DE2329", 0.7)}
SAIRA = os.path.join(TOOLS, "..", "latex", "fonts", "SairaExpanded-ExtraBold.ttf")
SANS = os.path.join(TOOLS, "..", "latex", "fonts", "SourceSansPro-Bold.otf")
SS = 2
FOCAL = np.array([0.0, 0.0, 105.0])
VIEWS = {   # name: (direction, up, parallel scale in mm: half the picture height)
    "front": ((1, -1.3, 0.8), (0, 0, 1), 175.0),
    "side": ((0, -1, 0), (0, 0, 1), 150.0),
    "top": ((0, 0, 1), (1, 0, 0), 175.0),
    "rear": ((-1, -1.2, 0.7), (0, 0, 1), 175.0),
    "pose": ((0.2, -1, 0.07), (0, 0, 1), 230.0),
}


_mesh = step2mesh.mesh


def _safe_mesh(shape):
    """The kit's mesher, but a shape that gives no triangles becomes a single point (skipped)."""
    try:
        return _mesh(shape)
    except TypeError:
        print("  no triangles in a shape; skipped")
        return pv.PolyData(np.zeros((1, 3)))


step2mesh.mesh = _safe_mesh


def load(step, tmp):
    idx = step2mesh.convert(step, tmp)
    return {e["name"]: pv.read(os.path.join(tmp, e["file"])) for e in idx}


def draw(parts, out, view, size=(1500, 1100), labels=()):
    direction, up, scale = VIEWS[view]
    focal = np.array([70.0, 0.0, 120.0]) if view == "pose" else FOCAL
    pl = pv.Plotter(off_screen=True, window_size=(size[0] * SS, size[1] * SS))
    pl.set_background("white")
    pl.enable_parallel_projection()
    lit = False
    for n, m in parts.items():
        if n.startswith("zz_") or m.n_cells == 0:
            continue
        light = scene.is_light(n)
        lit |= light
        scene._add(pl, m, scene.color_of(n), weight=scene.weight_of(n), light=light)
    for n, m in parts.items():
        for pre, (c, op) in GHOST.items():
            if n.startswith(pre):
                pl.add_mesh(m, color=c, opacity=op, smooth_shading=False)
    pl.remove_all_lights()
    if lit:
        pl.enable_ssao(radius=8.0, bias=0.8, kernel_size=64, blur=True)
    for pos, inten in (((1, -1.5, 2.2), 0.95), ((-1.5, -0.4, 0.8), 0.45), ((0.3, 1.5, 0.6), 0.3)):
        li = pv.Light(position=pos, focal_point=(0, 0, 0), intensity=inten, light_type="camera light")
        li.positional = False
        pl.add_light(li)
    d = np.array(direction, float)
    pl.camera.focal_point = focal
    pl.camera.position = focal + d / np.linalg.norm(d) * 2000
    pl.camera.up = up
    pl.camera.parallel_scale = scale
    pl.camera.clipping_range = (1.0, 5000.0)
    img = Image.fromarray(pl.screenshot(return_img=True))
    ren, H = pl.renderer, size[1] * SS
    draw_ = ImageDraw.Draw(img)
    for text, p, (dx, dy) in labels:
        ren.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0)
        ren.WorldToDisplay()
        x, y, _ = ren.GetDisplayPoint()
        a = np.array([x, H - y])
        scene._label(draw_, a + np.array([dx, dy]) * SS, text, anchor=a if (dx or dy) else None, size=24 * SS)
    pl.close()
    img = img.resize((size[0], size[1]), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.convert("P", palette=Image.ADAPTIVE, colors=256).save(out, optimize=True)
    return img


def sheet(images, titles, out):
    """Three concepts side by side, same view and scale, titled in the display face."""
    w, h = images[0].size
    top = 120
    s = Image.new("RGB", (w * len(images), h + top), "white")
    d = ImageDraw.Draw(s)
    f = ImageFont.truetype(SAIRA, 46)
    for i, (im, t) in enumerate(zip(images, titles)):
        s.paste(im.convert("RGB"), (i * w, top))
        d.text((i * w + 40, 40), t.upper(), font=f, fill=(31, 29, 26))
        d.rectangle([i * w + 40, 100, i * w + 140, 106], fill=(249, 91, 22))
    s.convert("P", palette=Image.ADAPTIVE, colors=256).save(out, optimize=True)


LABELS = {}   # concept id -> {view: [(text, point, (dx, dy))]}, filled by main from the JSON


def main():
    import json
    import tempfile
    src, out, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
    fronts, titles = [], []
    for cid in ids:
        info = json.load(open(os.path.join(src, f"{cid}.json")))
        rims = [("wheel_", "print_black")] if info.get("black_rims") else []    # one accent per robot
        scene.COLORS[:] = rims + [c for c in scene.COLORS if c != ("wheel_", "print_black")]
        with tempfile.TemporaryDirectory() as tmp:
            parts = load(os.path.join(src, f"{cid}.step"), tmp)
            for v in ("front", "side", "top", "rear"):
                im = draw(parts, os.path.join(out, f"rover-{cid}-{v}.png"), v)
                if v == "front":
                    fronts.append(im)
        with tempfile.TemporaryDirectory() as tmp:
            parts = load(os.path.join(src, f"{cid}-pose.step"), tmp)
            lab = [("lidar scan plane, z = 188.8 mm", (41, -255, 188.8), (-330, 40)),
                   ("camera at 20 degrees: 66 x 50 degree view", tuple(info["fov_point"]), (40, 150))]
            for b in info["lidar_blocked"]:
                a = np.radians((b[1] + b[2]) / 2)
                lab.append((f"lidar shadow {b[3]:.1f} deg", (41 + 200 * np.cos(a), 200 * np.sin(a), 188.8), (-60, -110)))
            draw(parts, os.path.join(out, f"rover-{cid}-pose.png"), "pose", labels=lab)
        titles.append(info["title"])
        print("drew", cid)
    if len(fronts) > 1:
        sheet(fronts, titles, os.path.join(out, "concepts.png"))


if __name__ == "__main__":
    main()
