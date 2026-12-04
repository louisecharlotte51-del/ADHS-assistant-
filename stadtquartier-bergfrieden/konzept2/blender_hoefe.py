"""
Konzept II „Höfe“ – Blender-Modell aus out/szene_hoefe.json (modell_hoefe.py): ein Objekt je Ebene (Hoftyp, EG-Aktivität,
Obergeschosse, Quartiersgarage, Kontext, Boden, Höfe, Bäume), Diagramm-Stil wie Konzept I (weiße Volumen, Linien, Designsystem-Farben).
Aufruf: python3 blender_hoefe.py [--render]   (bpy als Modul; mit Blender: blender -b --python blender_hoefe.py -- --render)
Ausgabe: out/konzept2_hoefe.blend, mit --render zusätzlich out/konzept2_luft.png
"""
import json, math, os, sys
import bpy, bmesh
from mathutils import Vector

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
arg = lambda k, d: ARGS[ARGS.index(k) + 1] if k in ARGS else d
SZENE = arg("--szene", os.path.join(OUT, "szene_hoefe.json"))          # Stand 6 von Konzept I nutzt dasselbe Skript
ZIEL = arg("--ziel", os.path.join(OUT, "konzept2_hoefe"))                # ohne Endung: <ziel>.blend, <ziel>_luft.png
S = json.load(open(SZENE))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
MATS = {}


def mat(rgb, leuchten=0.45):
    key = tuple(rgb)
    if key not in MATS:
        m = bpy.data.materials.new("m_%02x%02x%02x" % key)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c = tuple((v / 255) ** 2.2 for v in rgb) + (1,)
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value = 0.9
        b.inputs["Emission Color"].default_value = c                     # Grundhelligkeit ohne Umgebungslicht = rauschfrei
        b.inputs["Emission Strength"].default_value = leuchten
        m.diffuse_color = c                                                  # Farbe auch im Viewport (Solid → Material)
        MATS[key] = m
    return MATS[key]


def koll(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c


def objekt(name, bm, material, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(material)
    coll.objects.link(ob)
    return ob


def prisma(bm, ring, z0, z1):
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    if len(pts) < 3:
        return
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    try:
        f = bm.faces.new(vs)
    except ValueError:
        return
    if f.normal.z > 0:
        f.normal_flip()                                                     # Boden zeigt nach unten
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    neu = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=neu)


FARBE = {"EG_Aktivitaet": (241, 186, 188), "EG_Gewerbe": (241, 186, 188), "Quartiersgarage": (178, 145, 135), "Station": (209, 158, 99), "Kontext_Bestand": (240, 241, 242)}

# ---------------- Bebauung je Ebene ----------------
GEB, KON, BOD, BA = koll("Bebauung"), koll("Kontext"), koll("Boden"), koll("Baeume")
ebenen = {}
for k in S["koerper"]:
    ebenen.setdefault(k["ebene"], []).append(k)
for name, ks in ebenen.items():
    bm = bmesh.new()
    for k in ks:
        prisma(bm, k["ring"], k["z0"], k["z1"])
    dach = (205, 213, 165) if name == "Quartiersgarage" else FARBE.get(name, (255, 255, 255))
    objekt(name, bm, mat(dach if name != "Quartiersgarage" else FARBE[name]), GEB)
bm = bmesh.new()
for k in S["kontext"]:
    prisma(bm, k["ring"], 0, k["h"])
objekt("Kontext_Bestand", bm, mat(FARBE["Kontext_Bestand"], 0.4), KON)

# ---------------- Boden und Höfe (Dreiecke je Farbe) ----------------
nach_farbe = {}
for f in S["flaechen"]:
    nach_farbe.setdefault((f["ebene"] if f["ebene"] != "Boden" else "Boden", tuple(f["farbe"])), []).append(f)
for (ebene, rgb), fs in nach_farbe.items():
    bm = bmesh.new()
    for f in fs:
        vs = [bm.verts.new((x, y, f["z"])) for x, y in f["v"]]
        for i in range(0, len(f["f"]), 3):
            try:
                bm.faces.new((vs[f["f"][i]], vs[f["f"][i + 1]], vs[f["f"][i + 2]]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    objekt("%s_%02x%02x%02x" % ((ebene,) + rgb), bm, mat(rgb, 0.55), BOD)

# ---------------- Bäume: Stamm + Krone, ein Netz ----------------
bm = bmesh.new()
for x, y, r in S["baeume"]:
    h = max(6.0, r * 2.2)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.25, radius2=0.2, depth=h - r,
                          matrix=__import__("mathutils").Matrix.Translation((x, y, (h - r) / 2)))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=__import__("mathutils").Matrix.Translation((x, y, h - r * 0.6)))
objekt("Baeume", bm, mat((205, 213, 165), 0.5), BA)

# ---------------- Licht, Kamera, Linien ----------------
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 16
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
w = bpy.data.worlds.new("Himmel"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
sc.view_settings.view_transform = "Standard"
sonne = bpy.data.objects.new("Sonne", bpy.data.lights.new("Sonne", "SUN"))
sonne.data.energy = 2.2
sonne.data.angle = 0.0
sonne.rotation_euler = (math.radians(52), 0, math.radians(-35))
sc.collection.objects.link(sonne)
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
cam.data.clip_end = 5000
cam.data.type = "ORTHO"
mx, my = map(float, arg("--mitte", "10,90").split(","))                     # Bildmitte (lokal, m)
cam.data.ortho_scale = float(arg("--breite", "900"))
cam.location = Vector((mx - 160.0, my - 610.0, 620.0))
cam.rotation_euler = (Vector((mx, my, 0.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.use_freestyle = True
sc.render.line_thickness_mode = "ABSOLUTE"
sc.render.line_thickness = 0.55
fs = bpy.context.view_layer.freestyle_settings
fs.crease_angle = math.radians(140)
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Linien")
ls.select_by_collection = True
ls.collection = GEB
ls.linestyle = ls.linestyle or bpy.data.linestyles.new("Linien")
ls.linestyle.color = (0.02, 0.02, 0.02)
sc.render.resolution_x, sc.render.resolution_y = 2400, 1500

bpy.ops.wm.save_as_mainfile(filepath=ZIEL + ".blend", compress=True)
print("BLEND", ZIEL + ".blend", flush=True)
if "--render" in ARGS:
    sc.render.filepath = ZIEL.replace("_hoefe", "") + "_luft.png"
    sc.render.film_transparent = True
    bpy.ops.render.render(write_still=True)
    from PIL import Image                                                  # auf Papier legen (Designsystem #FEFEFD)
    bild = Image.open(sc.render.filepath).convert("RGBA")
    papier = Image.new("RGBA", bild.size, (254, 254, 253, 255))
    Image.alpha_composite(papier, bild).convert("RGB").save(sc.render.filepath)
    print("RENDER", sc.render.filepath, flush=True)
