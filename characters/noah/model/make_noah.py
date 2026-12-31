# Rebuilds Noah from scratch. Needs: pip install bpy pillow (Python 3.11)
# Skeleton, camera and lighting are copied unchanged from Ethan.
import bpy, math, os, json
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
IMG = os.path.join(ROOT, "images")
TEX = os.path.join(ROOT, "textures")
REF = os.path.join(ROOT, "references")
EYE = "3A2418"   # dark brown: Noah's eye colour

# ---------- faces ----------
INK, BROW, WHITE = (22, 18, 18, 255), (20, 18, 20, 255), (255, 255, 255, 255)
IRIS = tuple(int(EYE[i:i+2], 16) for i in (0, 2, 4)) + (255,)
NAMES = ["neutral", "happy", "surprised", "scared", "angry", "sad", "determined"]
def face(name):
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    outer, inner = {"neutral": (0, 8), "happy": (-22, -18), "surprised": (-62, -62), "scared": (-30, -68),
                    "angry": (-25, 45), "sad": (30, -38), "determined": (-4, 28)}[name]
    h = {"surprised": 98, "scared": 94, "angry": 60, "determined": 66, "happy": 70, "sad": 72, "neutral": 78}[name]
    for cx, s in ((330, 1), (694, -1)):
        a, b = (cx - 105 * s, 312 + outer), (cx + 100 * s, 312 + inner)
        d.line([a, b], fill=BROW, width=52)
        if cx > 512:   # notch in his left eyebrow
            x = cx + 30; y = 312 + (inner + outer) / 2
            d.line([(x + 16, y - 45), (x - 16, y + 45)], fill=(0, 0, 0, 0), width=22)
        d.ellipse([cx - 66, 455 - h, cx + 66, 455 + h], fill=INK)
        d.ellipse([cx - 54, 455 - h + 12, cx + 54, 455 + h - 12], fill=IRIS)
        d.ellipse([cx - 28, 427, cx + 28, 483], fill=INK)
        d.ellipse([cx + 10, 455 - h * .6, cx + 40, 455 - h * .6 + 30], fill=WHITE)
    if name == "neutral": d.line([(440, 710), (545, 712), (600, 696)], fill=INK, width=28, joint="curve")
    if name == "happy":
        d.chord([400, 610, 640, 790], 5, 175, fill=INK); d.rectangle([435, 705, 606, 726], fill=WHITE)
    if name == "surprised": d.ellipse([462, 665, 562, 785], fill=INK)
    if name == "scared": d.rounded_rectangle([408, 690, 616, 768], 36, fill=INK); d.rectangle([436, 700, 590, 718], fill=WHITE)
    if name == "angry": d.arc([404, 705, 620, 860], 220, 320, fill=INK, width=38)
    if name == "sad": d.arc([424, 712, 600, 840], 215, 325, fill=INK, width=30)
    if name == "determined": d.line([(424, 718), (600, 704)], fill=INK, width=38)
    p = os.path.join(TEX, "face-" + name + ".png"); im.save(p); return p
paths = {n: face(n) for n in NAMES}

# ---------- model ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = {"skin": "D9A27A", "hair": "171518", "jacket": "1E3154", "jacket_dark": "142340", "shirt": "303238",
       "trousers": "1C1C20", "seam": "3A3A42", "shoe": "141416", "sole": "4A4A52", "metal": "A9AFB8"}
def mat(n, hx):
    m = bpy.data.materials.new(n); m.use_nodes = True
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    rgb = [lin(int(hx[i:i+2], 16) / 255) for i in (0, 2, 4)]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = .7
    return m
M = {k: mat(k, v) for k, v in COL.items()}
def fabric(key):
    import random
    rnd = random.Random(7); n = 256
    base = [int(COL[key][i:i+2], 16) for i in (0, 2, 4)]
    im = Image.new("RGB", (n, n))
    for y in range(n):
        for x in range(n):
            k = (7 if (x + y) % 6 < 3 else -5) + rnd.randint(-6, 6)
            im.putpixel((x, y), tuple(max(0, min(255, c + k)) for c in base))
    p = os.path.join(TEX, key + "-fabric.png"); im.save(p)
    img = bpy.data.images.load(p); img.pack()
    nt = M[key].node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    b = nt.nodes["Principled BSDF"]; nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .75
fabric("jacket"); fabric("jacket_dark")
parts = []
def box(bone, color, c, size, bevel=.07, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o = bpy.context.object; o.scale = size; o.rotation_euler = [math.radians(a) for a in rot]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    md = o.modifiers.new("b", "BEVEL"); md.width = min(bevel, min(size) * .4); md.segments = 3
    bpy.ops.object.modifier_apply(modifier="b")
    o.data.materials.append(M[color])
    o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1.0, "REPLACE")
    parts.append(o); return o

# torso: dark tee under an open casual jacket
box("LowerTorso", "trousers", (0, 0, 2.22), (1.9, .95, .48))
box("LowerTorso", "seam", (0, 0, 2.44), (1.95, 1.0, .1), .02)                     # belt
box("LowerTorso", "metal", (0, -.51, 2.44), (.18, .05, .1), .01)
box("UpperTorso", "shirt", (0, 0, 3.27), (1.94, .94, 1.46), .12)
box("UpperTorso", "shirt", (0, 0, 4.02), (.86, .8, .12), .04)
box("UpperTorso", "jacket", (0, .34, 3.27), (2.1, .44, 1.5), .1)
for s_ in (-1, 1):
    box("UpperTorso", "jacket", (.71 * s_, -.18, 3.27), (.68, .76, 1.5), .1)
    box("UpperTorso", "jacket_dark", (.71 * s_, -.18, 2.56), (.71, .8, .14), .03)     # hem band
    box("UpperTorso", "metal", (.385 * s_, -.57, 3.22), (.035, .03, 1.34), .005)      # open zip
    box("UpperTorso", "jacket_dark", (.76 * s_, -.575, 3.0), (.36, .05, .07), .01, (0, 24 * s_, 0))  # pocket
box("UpperTorso", "jacket_dark", (0, .48, 4.07), (1.3, .26, .24), .08)              # stand collar
box("UpperTorso", "jacket_dark", (.64, -.12, 4.11), (.24, .8, .28), .06, (0, -8, 0))   # left side up
box("UpperTorso", "jacket_dark", (-.68, -.2, 4.02), (.4, .72, .12), .04, (0, -14, 0))  # right side folded
box("UpperTorso", "metal", (.385, -.6, 2.72), (.07, .04, .17), .015)               # zip pull
# arms (sleeves pushed up) and legs
for side, s_ in (("Left", 1), ("Right", -1)):
    ax, lx = 1.47 * s_, .49 * s_
    box(side + "UpperArm", "jacket", (ax, 0, 3.55), (.94, .96, .88), .1)
    box(side + "LowerArm", "jacket_dark", (ax, 0, 3.06), (1.0, 1.02, .24), .08)       # rolled cuff
    box(side + "LowerArm", "skin", (ax, 0, 2.69), (.76, .8, .56))
    box(side + "Hand", "skin", (ax, 0, 2.22), (.78, .8, .4))
    box(side + "UpperLeg", "trousers", (lx, 0, 1.68), (.93, .92, .72))
    box(side + "LowerLeg", "trousers", (lx, 0, .86), (.9, .9, .96))
    box(side + "LowerLeg", "seam", (lx, -.455, 1.2), (.6, .03, .28), .01)             # worn knee patch
    box(side + "LowerLeg", "trousers", (lx, 0, .45), (.96, .96, .14), .04)            # bunched hem
    box(side + "Foot", "shoe", (lx, -.1, .26), (.96, 1.14, .28), .1)
    box(side + "Foot", "sole", (lx, -.1, .07), (1.01, 1.19, .14), .03)
    for y in (-.46, -.28):
        box(side + "Foot", "seam", (lx, y, .41), (.46, .06, .05), .01)

# head and messy hair: no parting, uneven pointed tufts
box("Head", "skin", (0, 0, 4.66), (1.28, 1.16, 1.18), .28)
box("Head", "hair", (0, .08, 5.22), (1.40, 1.28, .34), .12)
box("Head", "hair", (0, .54, 4.82), (1.38, .32, .92), .12)
for x in (-.66, .66):
    box("Head", "hair", (x, .18, 4.96), (.16, .86, .50), .05)
    box("Head", "hair", (x * 1.04, -.05, 4.80), (.12, .24, .36), .04, (0, 12 if x > 0 else -12, 0))
def tuft(loc, r, depth, tilt_x, tilt_y):
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=r, radius2=.035, depth=depth, location=loc,
                                    rotation=(math.radians(tilt_x), math.radians(tilt_y), 0))
    o = bpy.context.object; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(M["hair"])
    o.vertex_groups.new(name="Head").add(range(len(o.data.vertices)), 1.0, "REPLACE"); parts.append(o)
for x, y, z, r, dp, tx_, ty_ in [
        (-.48, -.22, 5.46, .25, .46, 20, -46), (-.14, -.28, 5.54, .27, .52, 24, -12), (.22, -.20, 5.53, .26, .46, 14, 26),
        (.52, -.05, 5.42, .24, .46, 0, 56), (-.30, .22, 5.52, .28, .50, -18, -28), (.20, .26, 5.55, .29, .54, -22, 16),
        (-.55, .30, 5.28, .22, .44, -35, -60), (.50, .40, 5.28, .23, .44, -48, 48), (0, .60, 5.16, .28, .46, -70, 6),
        (-.42, -.56, 5.14, .16, .42, 150, 24), (-.08, -.60, 5.17, .17, .50, 160, -18), (.24, -.60, 5.20, .15, .34, 145, -34),
        (.50, -.54, 5.14, .15, .40, 155, -20),
        (-.46, .66, 4.96, .23, .48, -105, -20), (-.10, .70, 4.90, .25, .54, -115, 8), (.30, .68, 4.98, .24, .46, -100, 22),
        (-.30, .66, 4.58, .22, .46, -140, -12), (.14, .68, 4.54, .23, .50, -150, 10), (.48, .62, 4.62, .19, .40, -135, 30),
        (-.70, .18, 5.08, .19, .40, 0, -105), (.70, .08, 5.12, .19, .42, 6, 100), (-.69, .44, 4.76, .17, .36, -25, -125),
        (.69, .40, 4.72, .17, .36, -20, 128)]:
    tuft((x, y, z), r, dp, tx_, ty_)

def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = name; return o
body = join(list(parts), "Noah_Body"); parts.clear()

body.name = "Noah_Body"

# face plane
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -.592, 4.62), rotation=(math.radians(90), 0, 0))
fp = bpy.context.object; fp.name = "Noah_Face"
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
fm = bpy.data.materials.new("face"); fm.use_nodes = True
nt = fm.node_tree; b = nt.nodes["Principled BSDF"]; tx = nt.nodes.new("ShaderNodeTexImage")
nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
imgs = {}
for n, p in paths.items():
    imgs[n] = bpy.data.images.load(p); imgs[n].pack(); imgs[n].use_fake_user = True
tx.image = imgs["neutral"]; fp.data.materials.append(fm)
fp.vertex_groups.new(name="Head").add(range(4), 1.0, "REPLACE")

# ---------- skeleton (Roblox R15 names) ----------
arm = bpy.data.objects.new("Noah_Rig", bpy.data.armatures.new("Noah_Rig")); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
def bone(n, h, t, parent=None):
    e = arm.data.edit_bones.new(n); e.head, e.tail = h, t
    if parent: e.parent = arm.data.edit_bones[parent]
bone("HumanoidRootPart", (0, 0, 0), (0, 0, .5))
bone("LowerTorso", (0, 0, 2.0), (0, 0, 2.5), "HumanoidRootPart")
bone("UpperTorso", (0, 0, 2.5), (0, 0, 4.0), "LowerTorso")
bone("Head", (0, 0, 4.05), (0, 0, 5.3), "UpperTorso")
for side, s in (("Left", 1), ("Right", -1)):
    ax, lx = 1.47 * s, .49 * s
    bone(side + "UpperArm", (ax - .3 * s, 0, 3.8), (ax, 0, 3.13), "UpperTorso")
    bone(side + "LowerArm", (ax, 0, 3.13), (ax, 0, 2.42), side + "UpperArm")
    bone(side + "Hand", (ax, 0, 2.42), (ax, 0, 2.02), side + "LowerArm")
    bone(side + "UpperLeg", (lx, 0, 2.0), (lx, 0, 1.33), "LowerTorso")
    bone(side + "LowerLeg", (lx, 0, 1.33), (lx, 0, .37), side + "UpperLeg")
    bone(side + "Foot", (lx, 0, .37), (lx, -.4, .1), side + "LowerLeg")
bpy.ops.object.mode_set(mode="OBJECT")
for o in (body, fp):
    o.parent = arm; o.modifiers.new("rig", "ARMATURE").object = arm

# ---------- files ----------
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "noah.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "noah.glb"), export_format="GLB")
bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "noah.fbx"), add_leaf_bones=False,
                         path_mode="COPY", embed_textures=True, object_types={"ARMATURE", "MESH"})

# ---------- pictures ----------
sc.render.engine = "CYCLES"; sc.cycles.samples = 8; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = .55
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 1.8; sun.data.angle = math.radians(20)
def shot(name, angle, z=2.85, scale=6.0, size=(900, 1350)):
    a = math.radians(angle); t = Vector((0, 0, z))
    cam.location = t + Vector((math.sin(a) * 20, -math.cos(a) * 20, 0))
    cam.rotation_euler = (math.radians(90), 0, a)
    cam.data.ortho_scale = scale
    sun.rotation_euler = (math.radians(50), 0, a - math.radians(30))   # light follows camera
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = os.path.join(IMG, name + ".png")
    if not os.path.exists(sc.render.filepath): bpy.ops.render.render(write_still=True)

shot("front", 0); shot("three-quarter", 40); shot("side", 90); shot("back", 180)
for n in NAMES:
    tx.image = imgs[n]
    shot("face-" + n, 0, 4.85, 2.0, (700, 700))
    if n != "neutral": shot("front-" + n, 0)
tx.image = imgs["neutral"]
# wave pose: proves the skeleton moves
pb = arm.pose.bones
def turn(n, deg, axis="Y"):
    bpy.context.view_layer.update()
    h = pb[n].head.copy()
    pb[n].matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ pb[n].matrix
def reset():
    for p in pb: p.matrix_basis = Matrix()
turn("RightUpperArm", 100); turn("RightLowerArm", 65)
tx.image = imgs["happy"]; shot("wave", 0, size=(1200, 1350))
reset(); tx.image = imgs["neutral"]
turn("Head", -6); turn("LeftUpperArm", -5); turn("RightUpperArm", 5)
shot("standing", 20, size=(1100, 1350))
reset()
shot("face-close-up", 0, 4.9, 2.4, (1000, 800))

# ---------- design sheet ----------
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
INKS = (30, 30, 40)
sheet = Image.new("RGB", (2000, 2600), (232, 235, 240)); d = ImageDraw.Draw(sheet)
def put(n, x, y, w, label):
    im = Image.open(os.path.join(IMG, n + ".png")).convert("RGBA"); im.thumbnail((w, w * 2))
    sheet.paste(im, (x, y), im); d.text((x + w // 2, y + im.height + 10), label, font=F(28), fill=INKS, anchor="ma")
d.text((40, 30), "NOAH  -  design v1 (waiting for approval)", font=F(52), fill=INKS)
for i, n in enumerate(["front", "three-quarter", "side", "back", "standing"]):
    put(n, i * 400, 110, 400, n.upper())
for i, n in enumerate(NAMES):
    put("face-" + n, (i % 4) * 500 + 50, 790 + (i // 4) * 470, 400, n.upper())
put("wave", 1530, 1260, 420, "WAVE")
d.text((40, 1760), "EYES: DARK BROWN #" + EYE, font=F(40), fill=INKS)
put("face-close-up", 40, 1830, 760, "FACE CLOSE-UP")
d.text((860, 1760), "OUTFIT AND COLOURS", font=F(40), fill=INKS)
items = [("Dark brown eyes", EYE), ("Messy hair", COL["hair"]), ("Skin", COL["skin"]), ("Navy jacket", COL["jacket"]),
         ("Collar, rolled cuffs", COL["jacket_dark"]), ("Dark shirt", COL["shirt"]), ("Black trousers", COL["trousers"]),
         ("Belt, patches, laces", COL["seam"]), ("Black sneakers", COL["shoe"]), ("Soles", COL["sole"]), ("Zip, buckle", COL["metal"])]
for i, (label, hx) in enumerate(items):
    x, y = 860 + (i % 3) * 380, 1830 + (i // 3) * 140
    d.rectangle([x, y, x + 80, y + 80], fill="#" + hx, outline=INKS, width=2)
    d.text((x + 95, y + 10), label, font=F(22), fill=INKS); d.text((x + 95, y + 45), "#" + hx, font=F(22), fill=(90, 90, 100))
sheet.save(os.path.join(REF, "noah-design-sheet.png"))
json.dump({"eyes": "#" + EYE, **{k: "#" + v for k, v in COL.items()}}, open(os.path.join(REF, "colours.json"), "w"), indent=2)
print("done")
