"""The stage C pictures of the rover: writes the Blender jobs (render_blender.py) and composes the sheets.

    python pictures.py jobs <out dir> <img dir> [a b c]   # job_<c>.json and job_lineup.json in <out dir>
    python pictures.py sheets <out dir> <img dir> [a b c] # v2-<c>-sheet.png, v2-lineup.png

Pictures (docs/design/img): v2-<c>-hero.png (three-quarter front, studio, floor shadow), v2-<c>-sheet.png
(six views and the numbers), v2-lineup.png (the three side by side). Panels stay in <out dir>/panels.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "manual" / "latex" / "fonts"
FACE = [60.0, 125.0, -100.0, 100.0, 40.0, 185.0]            # the box the face panel frames (mm)
PANELS = [("front34", dict(az=34, el=15, lens=70, fill=0.9), "Three-quarter front"),
          ("front", dict(az=0, el=4, ortho=True, fill=0.92), "Front"),
          ("side", dict(az=90, el=2, ortho=True, fill=0.92), "Side (left)"),
          ("rear34", dict(az=146, el=17, lens=70, fill=0.9), "Three-quarter rear"),
          ("top", dict(az=0, el=89.0, ortho=True, fill=0.92), "Top"),
          ("face", dict(az=22, el=8, lens=85, fill=0.95, box=FACE), "The face")]


def jobs(out, img, which):
    out, img = pathlib.Path(out), pathlib.Path(img)
    (out / "panels").mkdir(parents=True, exist_ok=True)
    for c in which:
        mesh = str(out / c / "mesh")
        shots = [dict(out=str(img / f"v2-{c}-hero.png"), az=32, el=13, size=[2000, 1500], fill=0.82, lens=60)]
        shots += [dict(out=str(out / "panels" / f"{c}-{n}.png"), size=[900, 900], **kw) for n, kw, _ in PANELS]
        (out / f"job_{c}.json").write_text(json.dumps(dict(robots=[dict(mesh=mesh)], shots=shots, samples=128)))
    if len(which) == 3:
        robots = [dict(mesh=str(out / c / "mesh"), y=y) for c, y in zip(which, (-330.0, 0.0, 330.0))]
        (out / "job_lineup.json").write_text(json.dumps(dict(robots=robots, samples=128, shots=[
            dict(out=str(out / "panels" / "lineup.png"), az=28, el=11, size=[2400, 1150], fill=0.9, lens=50)])))


def _font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONTS / name), size)


def numbers(rep):
    r = rep["res"]
    opt = ", ".join(f"{k} {v:.0f} g" for k, v in r["options"].items()) or "none"
    return [
        f"Shell {r['shell']:.0f} g of the {r['budget']} g budget ({r['share']} % of the bare robot; options: {opt})   "
        f"robot {r['robot']} g   tip-over {r['tip'][0]:.0f} / {r['tip'][1]:.0f} deg   turn on the spot {r['drive']['spin'][1]} % of stall",
        f"Tyre gap {r['tyre'][0]:.1f} mm   {r['scan_margin']} mm under the lidar plane   Jetson headroom {r['jetson'][0]} mm   "
        f"air in {r['vents']['intake']} / out {r['vents']['exhaust']} mm2 (40 mm fan 1257)   speaker box {r.get('cavity', '-')} cm3",
    ]


def sheets(out, img, which):
    from PIL import Image, ImageDraw
    out, img = pathlib.Path(out), pathlib.Path(img)
    title, label, small = _font("SairaExpanded-ExtraBold.ttf", 54), _font("SourceSansPro-Semibold.otf", 30), _font("SourceSansPro-Regular.otf", 27)
    ink, grey, orange, paper = (31, 29, 26), (111, 106, 98), (249, 91, 22), (249, 245, 238)
    for c in which:
        rep = json.loads((out / c / "report.json").read_text())
        W, P, top = 2700, 900, 210
        sheet = Image.new("RGB", (W, top + 2 * P + 200), paper)
        d = ImageDraw.Draw(sheet)
        d.rectangle([0, 0, W, 14], fill=orange)
        d.text((60, 44), f"OLIVAW ROVER  CONCEPT {' '.join(rep['title'].split())}", font=title, fill=ink)
        d.text((60, 128), rep["line"], font=label, fill=grey)
        for i, (n, _, cap) in enumerate(PANELS):
            p = Image.open(out / "panels" / f"{c}-{n}.png").convert("RGB")
            x, y = (i % 3) * P, top + (i // 3) * P
            sheet.paste(p, (x, y))
            d.rectangle([x + 24, y + 22, x + 24 + 12, y + 22 + 34], fill=orange)
            d.text((x + 48, y + 20), cap, font=label, fill=(235, 232, 226))
        for k, line in enumerate(numbers(rep)):
            d.text((60, top + 2 * P + 30 + 44 * k), line, font=small, fill=ink)
        d.text((60, top + 2 * P + 30 + 44 * 2), "Designed, not built. CadQuery parts on the real frame, checked by checks2.py; "
               "Blender render. Masses are estimates.", font=small, fill=grey)
        _save(sheet, img / f"v2-{c}-sheet.png")
        hero = img / f"v2-{c}-hero.png"
        if hero.exists():
            _save(Image.open(hero).convert("RGB"), hero)
    lu = out / "panels" / "lineup.png"
    if len(which) == 3 and lu.exists():
        lu = Image.open(lu).convert("RGB")
        W, H = lu.size
        canvas = Image.new("RGB", (W, H + 170), paper)
        canvas.paste(lu, (0, 170))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, W, 14], fill=orange)
        d.text((60, 44), "OLIVAW ROVER  STAGE C  THREE SHELLS ON ONE FRAME", font=title, fill=ink)
        for c, x in zip(which, (0.2, 0.5, 0.8)):
            t = json.loads((out / c / "report.json").read_text())["title"]
            d.text((W * x - d.textlength(t, font=label) / 2, 120), t, font=label, fill=ink)
        _save(canvas, img / "v2-lineup.png")


def _save(im, path, max_w=2400):
    """Width at most max_w, then a 256-colour palette PNG (the set stays a few MB)."""
    from PIL import Image
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)


if __name__ == "__main__":
    {"jobs": jobs, "sheets": sheets}[sys.argv[1]](sys.argv[2], sys.argv[3], sys.argv[4:] or ["a", "b", "c"])
