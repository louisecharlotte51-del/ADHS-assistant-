"""
Stand 7 – zwei Perspektiven auf Augenhöhe aus dem 3D-Modell (out7/konzept1_stand7.blend), Collage-Stil wie das Beispiel der Nutzerin
(gedeckte Creme-, Rosé- und Salbeitöne, weiches Licht, Papierkorn). Schritt 1 (hier, bpy): Farben umstellen, Herz mit Sitzstufen und Dach
ergänzen, Kamera setzen, rendern; dazu Bildpunkte für Menschen (out7/persp_<name>_punkte.json). Schritt 2: perspektiven7_collage.py.
Aufruf: python3 perspektiven7.py [--test]
"""
import json, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out7")
TEST = "--test" in sys.argv
HERZ = (-10.0, -40.0)
ANSICHTEN = {   # Name: Kamera (x, y), Ziel (x, y, z), Brennweite, Menschen (Weltpunkte am Boden)
    "quartiersherz": dict(cam=(-24.0, -70.0, 4.0), ziel=(-2.0, -22.0), mm=24,
                          leute=[(-14, -54), (-4, -52), (-20, -46), (2, -46), (-8, -31), (-24, -58), (-12, -60), (6, -56), (-30, -50), (-2, -62),
                                 (-18, -36), (0, -36), (-21, -63), (-28, -60), (-16, -65)]),
    "wasserplatz": dict(cam=(172.0, -282.0, 2.6), ziel=(205.0, -420.0), mm=24,
                        leute=[(176, -298), (190, -304), (182, -316), (166, -300), (198, -296), (172, -326), (188, -332), (160, -312), (167, -291), (179, -289)]),
}


def lin(rgb):
    return tuple((v / 255) ** 2.2 for v in rgb) + (1,)


def faerben(m, rgb, leuchten=0.04):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(rgb)
    b.inputs["Emission Color"].default_value = lin(rgb)
    b.inputs["Emission Strength"].default_value = leuchten
    b.inputs["Roughness"].default_value = 1.0


def boden_farbe(hexcode):
    r, g, b = (int(hexcode[i:i + 2], 16) for i in (0, 2, 4))
    if b > r + 8 and b >= g - 6:
        return (158, 184, 184)                                   # Wasser
    if hexcode in ("e0aa77", "bcaa89"):
        return (200, 164, 140)                                   # Plätze
    if hexcode == "c48c51":
        return (150, 106, 98)                                    # Stufen
    if g > r + 4 and g > b:
        return (160, 168, 130) if g < 190 else (184, 188, 156)   # Grün
    if hexcode == "ffffff":
        return (212, 205, 195)                                   # Fahrbahn
    return (224, 214, 199)                                       # Wege, Höfe, Herzplatz


def herz():
    """Sitzstufen (Amphitheater) und schwebendes Dach auf sechs Stützen – im Plan nur als Bild."""
    bm = bmesh.new()
    for r0, r1, h in ((6.0, 8.5, 0.45), (8.5, 11.0, 0.9), (11.0, 13.5, 1.35)):
        for i in range(48):
            a0, a1 = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
            if math.pi * 0.35 < a0 < math.pi * 0.65:
                continue                                         # Zugang von Süden offen
            pts = [(HERZ[0] + r * math.cos(a) * 1.25, HERZ[1] + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            vs = [bm.verts.new((x, y, 0)) for x, y in pts] + [bm.verts.new((x, y, h)) for x, y in pts]
            for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm.faces.new([vs[j] for j in f])
    stufen = bpy.data.meshes.new("Herz_Stufen"); bm.to_mesh(stufen); bm.free()
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0)
    bmesh.ops.scale(bm, vec=(16.0, 11.0, 1.0), verts=bm.verts)
    r = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, 0, 0.35), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.translate(bm, vec=(HERZ[0], HERZ[1], 7.2), verts=bm.verts)
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.25, radius2=0.25, depth=7.2,
                              matrix=Matrix.Translation((HERZ[0] + 13 * math.cos(a), HERZ[1] + 8.5 * math.sin(a), 3.6)))
    dach = bpy.data.meshes.new("Herz_Dach"); bm.to_mesh(dach); bm.free()
    for me, rgb in ((stufen, (150, 106, 98)), (dach, (238, 233, 224))):
        m = bpy.data.materials.new(me.name); m.use_nodes = True; faerben(m, rgb)
        me.materials.append(m)
        ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob)


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "konzept1_stand7.blend"))
    sc = bpy.context.scene
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        if ob.users_collection[0].name == "Boden":
            ob.scale.z = 0.05                                     # Flächen-Schichtung (bis 0,6 m) auf Augenhöhe flach legen
        m = ob.data.materials[0].copy(); ob.data.materials[0] = m
        n = ob.name
        if n == "EG_Gewerbe":
            faerben(m, (166, 120, 110))
        elif n.startswith(("OG_", "Bebauung_")):
            faerben(m, (238, 232, 222), 0.06)
        elif n == "Kontext_Bestand":
            faerben(m, (228, 222, 212), 0.06)
        elif n == "Baeume":
            faerben(m, (126, 140, 98), 0.03)
        else:
            faerben(m, boden_farbe(n.split("_")[-1]), 0.04)
    herz()
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -0.01))                  # Grund überall (Flächen decken nicht alles ab)
    g = bpy.context.active_object; gm = bpy.data.materials.new("Grund"); gm.use_nodes = True; faerben(gm, (224, 214, 199)); g.data.materials.append(gm)
    b = bpy.data.objects["Baeume"]                                                        # runde, blättrige Kronen statt Ikosaeder
    b.modifiers.new("rund", "SUBSURF").render_levels = 2
    nt = b.data.materials[0].node_tree
    noise, ramp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    noise.inputs["Scale"].default_value = 1.6; noise.inputs["Detail"].default_value = 8
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = lin((98, 112, 76)), lin((176, 184, 140))
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    bsdf = nt.nodes["Principled BSDF"]
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    sc.render.use_freestyle = False
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 8 if TEST else 32
    sc.cycles.max_bounces = 2
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    w = sc.world
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.92, 0.9, 0.86, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    try:
        sc.view_settings.view_transform = "AgX"
    except TypeError:
        sc.view_settings.view_transform = "Filmic"
    sonne = bpy.data.objects["Sonne"]
    sonne.data.energy, sonne.data.angle = 3.8, math.radians(8)
    sonne.rotation_euler = (math.radians(50), 0, math.radians(35))            # Nachmittag aus Südwesten
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = (600, 800) if TEST else (1500, 2000)
    cam = bpy.data.objects["Kamera"]
    cam.data.type = "PERSP"
    cam.data.clip_start, cam.data.clip_end = 0.3, 3000
    cam.data.sensor_width = 36
    for name, a in ANSICHTEN.items():
        cam.data.lens = a["mm"]
        cam.location = Vector(a["cam"])
        cam.rotation_euler = (Vector((*a["ziel"], a["cam"][2])) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler.x = math.radians(90)                                # waagrecht: senkrechte Kanten bleiben senkrecht
        cam.data.shift_y = -0.14                                               # Horizont höher, mehr Platz und Boden im Bild
        bpy.context.view_layer.update()
        pfad = os.path.join(OUT, f"persp_{name}_roh.png")
        sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)
        punkte = []
        for x, y in a["leute"]:
            p = world_to_camera_view(sc, cam, Vector((x, y, 0)))
            k = world_to_camera_view(sc, cam, Vector((x, y, 1.7)))
            if 0 < p.x < 1 and 0 < p.y < 1 and p.z > 0:
                punkte.append(dict(u=p.x, v=1 - p.y, h=abs(k.y - p.y), tiefe=p.z))
        json.dump(punkte, open(os.path.join(OUT, f"persp_{name}_punkte.json"), "w"))
        print("RENDER", pfad, len(punkte), "Menschen", flush=True)


main()
