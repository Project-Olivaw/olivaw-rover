"""The Vector shell's pictures: writes the Blender jobs (../shell-v2/render_blender.py) and composes the sheet and the
exploded view's labels. Run by run.sh.

    python pictures.py jobs <out dir> <repo>      # job_*.json and the exploded index in <out dir>
    python pictures.py sheet <out dir> <repo>     # docs/design/img/d-sheet.png, docs/manual/img/shell-exploded.png

Pictures: docs/manual/img/hero-shell-color.png (README, manual chapter E), hero-shell-color-back.png,
hero-shell-cutout.png (the video's title and thumbnail),
shell-exploded.png, e1.png to e10.png (steps.py), docs/design/img/d-sheet.png (six views and the numbers).
"""
import json
import pathlib
import shutil
import sys

import steps

LIGHT = dict(light=0.62, key=0.42)                  # the key light low enough that the white facets keep their shading
PANELS = [("front34", 34, 13, False, "Three-quarter front"), ("side", 90, 3, True, "Side (left)"), ("front", 0, 3, True, "Front"),
          ("back34", 146, 16, False, "Three-quarter back"), ("right34", -58, 20, False, "Right: the Jetson's connectors"), ("low", 18, 3, False, "Low, the splitter")]
# How far each piece of the shell flies out (mm), first match wins.
FLY = [("shell_hub_cap_l", (0, 75, 0)), ("shell_hub_cap_r", (0, -75, 0)), ("shell_splitter", (105, 0, -12)), ("shell_nose_bars", (128, 0, -12)),
       ("shell_glacis_slash", (92, 0, 20)), ("shell_glacis", (70, 0, 20)), ("shell_eye", (92, 0, 20)), ("eye_", (70, 0, 20)),
       ("shell_tail_light", (-88, 0, 0)), ("shell_tail", (-65, 0, 0)), ("shell_diffuser", (-115, 0, -10)), ("shell_model", (-60, 0, 95)), ("shell_visor", (45, 0, 185)),
       ("shell_brow", (62, 0, 192)), ("shell_lamp", (62, 0, 185)), ("shell_collar", (0, 0, 150)), ("shell_hull_slash", (0, 0, 95)), ("shell_hull", (0, 0, 95)),
       ("shell_tag", (0, 0, 95)), ("shell_voice", (0, 70, 0))]
SIDE = [("shell_wing", (0, 70, 45)), ("shell_mast", (0, 70, 75)), ("shell_skirt", (0, 120, 0)), ("shell_name", (0, 140, 0))]
LOOSE = ("hw_", "ref_voice", "pcb_voice")          # screws and the voice parts stay out of the exploded view


def fly(name):
    for pre, at in SIDE:
        if name.startswith(pre):
            left = "_l" in name[len(pre):] or pre == "shell_mast"
            return [at[0], at[1] if left else -at[1], at[2]]
    return next((list(at) for pre, at in FLY if name.startswith(pre)), [0, 0, 0])


def jobs(out, repo):
    out, repo = pathlib.Path(out), pathlib.Path(repo)
    (out / "panels").mkdir(parents=True, exist_ok=True)
    mesh, ex = out / "mesh", out / "exploded"
    img = repo / "docs/manual/img"
    shots = [dict(out=str(img / "hero-shell-color.png"), az=33, el=12, size=[1700, 1200], fill=0.98, lens=58),
             dict(out=str(img / "hero-shell-color-back.png"), az=146, el=17, size=[1700, 1200], fill=0.98, lens=58)]
    shots += [dict(out=str(out / "panels" / f"{n}.png"), az=az, el=el, size=[900, 700], fill=0.92, lens=62, ortho=o) for n, az, el, o, _ in PANELS]
    (out / "job_main.json").write_text(json.dumps(dict(robots=[dict(mesh=str(mesh))], shots=shots, samples=180, **LIGHT)))
    (out / "job_cutout.json").write_text(json.dumps(dict(robots=[dict(mesh=str(mesh))], samples=180, cutout=True, light=0.8, key=0.42, shots=[
        dict(out=str(img / "hero-shell-cutout.png"), az=33, el=12, size=[1500, 1200], fill=0.98, lens=58)])))
    shutil.rmtree(ex, ignore_errors=True)
    shutil.copytree(mesh, ex)
    index = json.loads((mesh / "index.json").read_text())
    index = {f: dict(c=c, at=fly(f[:-4])) for f, c in index.items() if not f.startswith(LOOSE)}
    (ex / "index.json").write_text(json.dumps(index))
    (out / "job_exploded.json").write_text(json.dumps(dict(robots=[dict(mesh=str(ex))], samples=180, **LIGHT, floor="#4A4742", shots=[
        dict(out=str(img / "shell-exploded.png"), az=38, el=20, size=[1800, 1350], fill=1.1, lens=75)])))

    screws = json.loads((repo / "hardware/cad/shell-fasteners.json").read_text())
    lengths = {f"hw_{f['name']}": f["length"] for f in screws}
    for s in steps.STEPS:
        (out / f"job_{s}.json").write_text(json.dumps(steps.job(s, out, mesh, img, lengths)))


def sheet(out, repo):
    from PIL import Image, ImageDraw, ImageFont
    out, repo = pathlib.Path(out), pathlib.Path(repo)
    for s in steps.STEPS:                                     # rendered at 1500, kept at 1100: sharper edges, smaller files
        p = repo / "docs/manual/img" / f"{s}.png"
        im = Image.open(p).convert("RGB")
        if im.width > 1100:
            im.resize((1100, round(1100 * im.height / im.width)), Image.LANCZOS).save(p, optimize=True)
    p = repo / "docs/manual/img/hero-shell-cutout.png"
    im = Image.open(p)
    im.crop(im.getchannel("A").getbbox()).save(p, optimize=True)
    fonts = repo / "docs/manual/latex/fonts"
    f = lambda n, s: ImageFont.truetype(str(fonts / n), s)  # noqa: E731
    title, label, small = f("SairaExpanded-ExtraBold.ttf", 54), f("SourceSansPro-Semibold.otf", 30), f("SourceSansPro-Regular.otf", 27)
    ink, grey, orange, paper = (31, 29, 26), (111, 106, 98), (249, 91, 22), (249, 245, 238)
    W, PW, PH, top = 2700, 900, 700, 210
    im = Image.new("RGB", (W, top + 2 * PH + 150), paper)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=orange)
    d.text((60, 44), "OLIVAW ROVER  THE VECTOR SHELL", font=title, fill=ink)
    d.text((60, 128), "Concept B in full: a swept visor on the roof, a hull that falls to the back, a four-facet glacis, pitched wings with ribbed skirts, "
           "a finned diffuser.", font=label, fill=grey)
    for i, (n, *_, cap) in enumerate(PANELS):
        p = Image.open(out / "panels" / f"{n}.png").convert("RGB")
        x, y = (i % 3) * PW, top + (i // 3) * PH
        im.paste(p, (x, y))
        d.rectangle([x + 24, y + 22, x + 36, y + 56], fill=orange)
        d.text((x + 48, y + 20), cap, font=label, fill=(235, 232, 226))
    line = json.loads((out / "numbers.json").read_text())["line"]
    d.text((60, top + 2 * PH + 40), line, font=small, fill=ink)
    d.text((60, top + 2 * PH + 88), "Designed and simulated, not built. CadQuery parts on the real frame; Blender render.", font=small, fill=grey)
    im.save(repo / "docs/design/img/d-sheet.png", optimize=True)


if __name__ == "__main__":
    {"jobs": jobs, "sheet": sheet}[sys.argv[1]](sys.argv[2], sys.argv[3])
