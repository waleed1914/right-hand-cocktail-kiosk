"""
Render preview images of the assembled TV with Blender.

    "C:/Program Files/Blender Foundation/Blender 5.0/blender.exe" -b -P enclosure-v2/render.py

Reads out/preview/*.stl (written by tv_enclosure.py) and writes out/render_*.png
"""
import math
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(HERE, "out", "preview")
OUT = os.path.join(HERE, "out")

COLORS = {
    "body": (0.16, 0.68, 0.68), "back_cover": (0.16, 0.68, 0.68),
    "bezel": (0.42, 0.17, 0.72),
    "control_panel": (0.95, 0.95, 0.95), "electronics_tray": (0.9, 0.9, 0.9),
    "speaker_grille": (1.0, 0.78, 0.10), 
    **{f"foot_{e}_{d}": (1.0, 0.78, 0.10) for e in ("front", "back") for d in ("left", "right")},
    "knob_cap": (1.0, 0.78, 0.10), "antenna_dome": (1.0, 0.78, 0.10),
    "deco_triangle": (1.0, 0.78, 0.10),
    "knob_base_power": (1.0, 0.18, 0.58), "knob_base_dummy": (1.0, 0.18, 0.58),
    "base_plinth": (1.0, 0.18, 0.58), "antenna_tip": (1.0, 0.18, 0.58),
    "deco_bolt_top": (1.0, 0.18, 0.58), "deco_bolt_corner": (1.0, 0.18, 0.58), "deco_dot": (1.0, 0.18, 0.58),
    "deco_checker_front": (0.95, 0.95, 0.95), "deco_checker_vertical": (0.95, 0.95, 0.95), "deco_checker_wrap_left": (0.95, 0.95, 0.95),
    "deco_checker_wrap_right": (0.95, 0.95, 0.95),
    "antenna_rod_optional": (0.8, 0.8, 0.85),
    "ref_display": (0.05, 0.3, 0.6), "ref_screen": (0.02, 0.02, 0.06),
    "ref_checker_black": (0.03, 0.03, 0.03),
    "ref_speaker_cloth": (0.01, 0.01, 0.01),
    "ref_speaker": (0.05, 0.05, 0.05), "ref_cells": (0.1, 0.5, 0.2),
}
METAL = {"antenna_rod_optional"}
# visible area of the display (matches XB, ZB, AA_W, AA_H, T in tv_enclosure.py)
SCREEN = {"x": -19.0, "y": 2.7, "z": 90.0, "w": 154.08, "h": 85.92}


def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 0.25 if name in METAL else 0.45
    bsdf.inputs["Metallic"].default_value = 1.0 if name in METAL else 0.0
    if name == "ref_screen":
        bsdf.inputs["Roughness"].default_value = 0.05
    return m


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    if sc.render.engine == "CYCLES":
        sc.cycles.samples = 64
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1100
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.06, 0.04, 0.09, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

    objs = {}
    for fn in sorted(os.listdir(PREV)):
        if not fn.endswith(".stl"):
            continue
        name = fn[:-4]
        bpy.ops.wm.stl_import(filepath=os.path.join(PREV, fn))
        ob = bpy.context.selected_objects[0]
        ob.name = name
        ob.data.materials.append(mat(name, COLORS.get(name, (0.7, 0.7, 0.7))))
        objs[name] = ob
    # show the real menu artwork on the screen (800x480 Nextion background)
    img = os.path.join(HERE, "..", "nextion-assets", "main-menu", "main-menu-complete.jpg")
    if os.path.exists(img):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(SCREEN["x"], SCREEN["y"], SCREEN["z"]),
                                         rotation=(math.radians(90), 0, 0))
        pl = bpy.context.object
        pl.scale = (SCREEN["w"], SCREEN["h"], 1)
        m = bpy.data.materials.new("screen_img")
        m.use_nodes = True
        nt = m.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.3
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
        pl.data.materials.append(m)
    # floor
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -28.0))
    bpy.context.object.data.materials.append(mat("floor", (0.12, 0.1, 0.14)))

    def light(name, loc, energy, size=400, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size, ld.color = energy, size, color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 70, 90)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)

    light("key", (-500, -700, 700), 6.0e6)
    light("fill", (700, -400, 300), 2.5e6, color=(1, 0.6, 0.9))
    light("rim", (0, 600, 600), 2.5e6, color=(0.6, 0.8, 1))
    return sc, objs


def shoot(sc, path, loc, target=(0, 70, 95), lens=50):
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = lens
    cam_d.clip_end = 10000
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


sc, objs = setup()
shoot(sc, os.path.join(OUT, "render_front.png"), (-330, -620, 330))
shoot(sc, os.path.join(OUT, "render_left.png"), (-640, -330, 230), target=(-60, 40, 90))
shoot(sc, os.path.join(OUT, "render_straight.png"), (0, -900, 110), target=(0, 0, 100), lens=55)
shoot(sc, os.path.join(OUT, "render_corner.png"), (-420, -330, 90), target=(-125, 20, 20), lens=85)
shoot(sc, os.path.join(OUT, "render_bolt.png"), (40, -420, 230), target=(88, 0, 150), lens=100)
shoot(sc, os.path.join(OUT, "render_grille.png"), (20, -420, 170), target=(108, 0, 44), lens=110)
objs["deco_bolt_top"].hide_render = True
shoot(sc, os.path.join(OUT, "render_bolt_pocket.png"), (40, -420, 230), target=(88, 0, 150), lens=100)
objs["deco_bolt_top"].hide_render = False
for n in ("back_cover",):
    objs[n].hide_render = True
shoot(sc, os.path.join(OUT, "render_back_open.png"), (380, 640, 380), target=(0, 60, 70))
