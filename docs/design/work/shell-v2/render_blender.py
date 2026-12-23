"""Blender (headless) renders of the rover's stage C concepts (adapted from estel's render_blender.py): brand colours as materials, a soft studio, a floor
with contact shadows, Cycles with denoising. Run by run.sh:

    Blender -b --factory-startup -P render_blender.py -- <job.json>

job.json: {"robots": [{"mesh": dir, "y": offset mm, "x": offset mm}], "shots": [{"out": png, "az": deg,
"el": deg, "size": [w, h], "box": [x0, x1, y0, y1, z0, z1] mm (optional framing), "fill": fraction,
"lens": mm, "ortho": bool}], "samples": n}.
az is measured from the robot's front (+x) towards its left (+y); el above the horizon.
"""
import json
import math
import sys

import bpy
from mathutils import Vector

COLORS = {"white": "#F3F1EC", "orange": "#F95B16", "black": "#2B2A28", "tpu": "#1E1D1C", "ice": "#78C4E0",
          "yellow": "#FDC507", "red": "#DE2329", "steel": "#8C949C", "screen": "#5FC8F0", "grey": "#6F6A62",
          "glass": "#0B0E12", "dark": "#3A3936", "lamp": "#FFD45A", "redlamp": "#FF3B30"}
ROUGH = {"white": 0.38, "orange": 0.42, "black": 0.45, "tpu": 0.85, "ice": 0.55, "yellow": 0.6, "red": 0.35,
         "steel": 0.3, "grey": 0.5, "glass": 0.06, "dark": 0.5, "lamp": 0.2, "redlamp": 0.2}
GLOW = {"screen": 3.5, "lamp": 4.0, "redlamp": 4.0}
MM = 0.001


def hex_rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


_mats = {}


def material(key):
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    col = COLORS.get(key, key if key.startswith("#") else "#999999")
    bsdf.inputs["Base Color"].default_value = hex_rgb(col)
    bsdf.inputs["Roughness"].default_value = ROUGH.get(key, 0.5)
    if key == "steel":
        bsdf.inputs["Metallic"].default_value = 1.0
    if key in GLOW:
        bsdf.inputs["Emission Color"].default_value = hex_rgb(COLORS[key])
        bsdf.inputs["Emission Strength"].default_value = GLOW[key]
    if key in ("white", "orange", "ice", "yellow", "red"):
        bsdf.inputs["Coat Weight"].default_value = 0.15
        bsdf.inputs["Coat Roughness"].default_value = 0.25
    bev = nt.nodes.new("ShaderNodeBevel")                     # crisp edges catch the light (0.35 mm round)
    bev.inputs["Radius"].default_value = 0.35 * MM
    bev.samples = 6
    nt.links.new(bev.outputs["Normal"], bsdf.inputs["Normal"])
    _mats[key] = m
    return m


def load_robot(mesh_dir, y_off, x_off, root_name):
    index = json.load(open(f"{mesh_dir}/index.json"))
    root = bpy.data.objects.new(root_name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x_off * MM, y_off * MM, 0)
    objs = []
    for f, col in index.items():
        at = [0.0, 0.0, 0.0]
        if isinstance(col, dict):                             # {"c": colour, "at": [x, y, z] mm}: exploded views (stage D)
            col, at = col["c"], col["at"]
        bpy.ops.wm.stl_import(filepath=f"{mesh_dir}/{f}")
        o = bpy.context.selected_objects[0]
        o.name = f[:-4]
        o.scale = (MM, MM, MM)
        o.location = [v * MM for v in at]
        o.parent = root
        o.data.materials.clear()
        o.data.materials.append(material(col))
        try:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
        except Exception:  # noqa: BLE001 - older or newer API: flat shading is acceptable
            pass
        objs.append(o)
    return root, objs


def studio(floor_hex, wall_hex):
    """A cyclorama (floor curving up into the back wall), key, fill and rim area lights, a dim world."""
    import bmesh
    me = bpy.data.meshes.new("cyc")
    bm = bmesh.new()
    W, R, n = 6.0, 0.8, 24
    prof = [(-3.0, 0.0), (1.2, 0.0)] + [(1.2 + R * math.sin(math.pi / 2 * i / n), R - R * math.cos(math.pi / 2 * i / n)) for i in range(1, n + 1)] + [(1.2 + R, 4.0)]
    rows = []
    for y in (-W, W):
        rows.append([bm.verts.new((-x, y, z)) for x, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    bm.to_mesh(me)
    cyc = bpy.data.objects.new("cyc", me)
    bpy.context.collection.objects.link(cyc)
    m = bpy.data.materials.new("floor")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_rgb(floor_hex)
    b.inputs["Roughness"].default_value = 0.55
    cyc.data.materials.append(m)
    for p in cyc.data.polygons:
        p.use_smooth = True
    w = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = hex_rgb(wall_hex)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
    return cyc


def light(name, loc, target, size, power, hex_col="#FFFFFF"):
    d = bpy.data.lights.new(name, "AREA")
    d.size, d.energy, d.color = size, power, hex_rgb(hex_col)[:3]
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    direction = Vector(target) - Vector(loc)
    o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return o


def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def shoot(cam, shot, objs):
    sc = bpy.context.scene
    w, h = shot["size"]
    sc.render.resolution_x, sc.render.resolution_y = w, h
    if "box" in shot:
        b = [v * MM for v in shot["box"]]
        lo, hi = Vector((b[0], b[2], b[4])), Vector((b[1], b[3], b[5]))
    else:
        lo, hi = bounds(objs)
    centre = (lo + hi) / 2
    az, el = math.radians(shot["az"]), math.radians(shot["el"])
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    cam.data.lens = shot.get("lens", 85)
    span = max((hi - lo).length, 0.05)
    if shot.get("ortho"):
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = span / shot.get("fill", 0.8)
        cam.location = centre + d * 3.0
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = shot["out"]
        bpy.ops.render.render(write_still=True)
        cam.data.type = "PERSP"
        return
    fov = 2 * math.atan(cam.data.sensor_width / 2 / cam.data.lens)
    aspect = min(1.0, w / h)
    dist = span / shot.get("fill", 0.8) / (2 * math.tan(fov / 2) * aspect)
    cam.location = centre + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = shot["out"]
    bpy.ops.render.render(write_still=True)


def main(job_path):
    job = json.load(open(job_path))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for dv in prefs.devices:
            dv.use = dv.type == "METAL"
        sc.cycles.device = "GPU"
    except Exception:  # noqa: BLE001
        pass
    sc.cycles.samples = job.get("samples", 160)
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "Medium High Contrast"
    sc.render.film_transparent = False
    objs = []
    for i, r in enumerate(job["robots"]):
        _, o = load_robot(r["mesh"], r.get("y", 0.0), r.get("x", 0.0), f"robot{i}")
        objs += o
    rig = bpy.data.objects.new("rig", None)
    bpy.context.collection.objects.link(rig)
    cyc = studio(job.get("floor", "#3A3834"), job.get("wall", "#2A2926"))
    if job.get("cutout"):                                     # the robot alone on a transparent ground (video cards)
        cyc.hide_render, sc.render.film_transparent = True, True
    lo, hi = bounds(objs)
    c = Vector((0, 0, (lo.z + hi.z) / 2))
    s = max((hi - lo).length, 0.3)
    k = job.get("light", 1.0)
    rigged = [cyc, light("key", (1.0 * s, 1.5 * s, c.z + 1.9 * s), c, 0.9 * s, k * job.get("key", 1.0) * 170 * s * s, "#FFF1E2"),
              light("fill", (1.6 * s, -1.4 * s, c.z + 0.3 * s), c, 2.0 * s, k * 28 * s * s, "#E8F0FF"),
              light("rim", (-1.5 * s, -1.0 * s, c.z + 1.5 * s), c, 0.6 * s, k * 220 * s * s, job.get("rim", "#B5E4F5")),
              light("rim2", (-1.3 * s, 1.3 * s, c.z + 1.2 * s), c, 0.6 * s, k * job.get("key", 1.0) * 130 * s * s, "#FFE0C8"),
              light("top", (0.2 * s, 0, c.z + 2.4 * s), c, 1.2 * s, k * job.get("key", 1.0) * 55 * s * s, "#FFFFFF")]
    for o in rigged:
        o.parent = rig
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    for shot in job["shots"]:
        rig.rotation_euler = (0, 0, math.radians(shot["az"]))
        shoot(cam, shot, objs)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
