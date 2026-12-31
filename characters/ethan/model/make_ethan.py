# Rebuilds Ethan from scratch. Needs: pip install bpy pillow (Python 3.11)
import bpy, math, os, sys
from mathutils import Vector
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
FACES = os.path.join(HERE, "faces")

# ---------- faces (drawn once, swapped for expressions) ----------
INK, BROW, WHITE = (28, 24, 28, 255), (74, 45, 30, 255), (255, 255, 255, 255)
def face(name):
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    brows = {"neutral": (0, 0), "happy": (-25, -25), "surprised": (-70, -70), "scared": (-70, -10),
             "angry": (50, -30), "sad": (-45, 20), "determined": (25, -10)}[name]
    for cx, s in ((330, 1), (694, -1)):
        inner, outer = brows
        d.line([(cx - 100 * s, 300 + outer), (cx + 100 * s, 300 + inner)], fill=BROW, width=42)
        h = {"surprised": 125, "scared": 118, "angry": 72, "determined": 75, "sad": 85}.get(name, 100)
        if name == "happy":
            d.arc([cx - 80, 390, cx + 80, 540], 200, 340, fill=INK, width=42)
        else:
            d.ellipse([cx - 68, 450 - h, cx + 68, 450 + h], fill=INK)
            r = 20 if name == "scared" else 28
            d.ellipse([cx - r + 18, 450 - h * .55, cx + r + 18, 450 - h * .55 + 2 * r], fill=WHITE)
    if name == "neutral": d.arc([392, 580, 632, 750], 35, 145, fill=INK, width=32)
    if name == "happy":
        d.chord([352, 560, 672, 830], 0, 180, fill=INK); d.rectangle([390, 697, 634, 725], fill=WHITE)
    if name == "surprised": d.ellipse([447, 660, 577, 820], fill=INK)
    if name == "scared": d.rounded_rectangle([392, 690, 632, 790], 45, fill=INK); d.rectangle([420, 700, 604, 722], fill=WHITE)
    if name == "angry": d.arc([392, 710, 632, 880], 215, 325, fill=INK, width=38)
    if name == "sad": d.arc([412, 720, 612, 860], 220, 320, fill=INK, width=32)
    if name == "determined": d.line([(410, 728), (540, 728), (625, 695)], fill=INK, width=34, joint="curve")
    p = os.path.join(FACES, name + ".png"); im.save(p); return p

NAMES = ["neutral", "happy", "surprised", "scared", "angry", "sad", "determined"]
paths = {n: face(n) for n in NAMES}

# ---------- model ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = {"skin": "F1C29A", "hair": "5A3825", "hoodie": "1F7A8C", "hoodie_dark": "155866", "trim": "F28C28",
       "jeans": "2B3A55", "shoe": "F2F2F2", "sole": "3A3A40", "band": "17171C", "glow": "5CF2E3"}
def mat(n, hx):
    m = bpy.data.materials.new(n); m.use_nodes = True
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    rgb = [lin(int(hx[i:i+2], 16) / 255) for i in (0, 2, 4)]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = .7
    return m
M = {k: mat(k, v) for k, v in COL.items()}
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

# torso
box("LowerTorso", "jeans", (0, 0, 2.22), (1.9, .95, .48))
box("LowerTorso", "hoodie_dark", (0, 0, 2.49), (2.02, 1.04, .2))
box("UpperTorso", "hoodie", (0, 0, 3.27), (2.0, 1.0, 1.46), .12)
box("UpperTorso", "hoodie_dark", (0, -.52, 2.85), (1.2, .08, .48))          # pocket
box("UpperTorso", "trim", (0, -.515, 3.52), (.07, .05, .86), .01)           # zip
for x in (-.24, .24):
    box("UpperTorso", "shoe", (x, -.55, 3.68), (.06, .06, .5), .02)         # drawstrings
    box("UpperTorso", "trim", (x, -.55, 3.40), (.09, .09, .12), .02)
for i, (dx, dz) in enumerate([(0, 0), (.13, 0), (0, -.13), (.26, -.13)]):   # pixel badge
    box("UpperTorso", "glow", (.45 + dx, -.52, 3.65 + dz), (.12, .05, .12), .01)
box("UpperTorso", "hoodie_dark", (0, .58, 3.66), (1.35, .34, .62), .15)     # hood
box("UpperTorso", "hoodie_dark", (0, 0, 4.02), (1.0, .85, .14))             # collar
# arms and legs (his left side is +X)
for side, s in (("Left", 1), ("Right", -1)):
    ax, lx = 1.47 * s, .49 * s
    box(side + "UpperArm", "hoodie", (ax, 0, 3.55), (.9, .92, .86))
    box(side + "LowerArm", "hoodie", (ax, 0, 2.82), (.86, .88, .66))
    box(side + "LowerArm", "trim", (ax, 0, 2.47), (.9, .92, .12), .03)
    box(side + "Hand", "skin", (ax, 0, 2.22), (.78, .8, .4))
    box(side + "UpperLeg", "jeans", (lx, 0, 1.68), (.93, .92, .72))
    box(side + "LowerLeg", "jeans", (lx, 0, .86), (.9, .9, .96))
    box(side + "LowerLeg", "hoodie_dark", (lx, 0, .42), (.94, .94, .12), .03)
    box(side + "Foot", "shoe", (lx, -.08, .24), (.94, 1.08, .26))
    box(side + "Foot", "sole", (lx, -.08, .06), (.98, 1.12, .12), .03)
    box(side + "Foot", "trim", (lx + .475 * s, -.08, .25), (.04, .7, .09), .01)
    for y in (-.38, -.22):
        box(side + "Foot", "trim", (lx, y, .385), (.5, .06, .05), .01)
box("LeftLowerArm", "band", (1.47, 0, 2.6), (.93, .95, .14), .03)           # wristband
box("LeftLowerArm", "glow", (1.47, -.48, 2.6), (.2, .05, .1), .01)
# head and hair
box("Head", "skin", (0, 0, 4.66), (1.28, 1.16, 1.18), .28)
box("Head", "hair", (0, .06, 5.22), (1.42, 1.30, .32), .1)
box("Head", "hair", (0, .54, 4.82), (1.40, .32, .9), .1)
for x in (-.66, .66): box("Head", "hair", (x, .18, 4.95), (.14, .85, .5), .04)
for x, z, w, a in [(-.45, 5.20, .46, -14), (-.07, 5.18, .46, -20), (.32, 5.22, .50, -10)]:
    box("Head", "hair", (x, -.57, z), (w, .22, .24), .05, (0, a, 0))        # fringe
for x, y, a in [(-.3, -.1, -16), (.22, .12, 14), (.05, -.35, -6)]:
    box("Head", "hair", (x, y, 5.42), (.55, .55, .2), .06, (0, a, 0))       # messy tuft

bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
body = bpy.context.object; body.name = "Ethan_Body"

# face plane
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -.592, 4.62), rotation=(math.radians(90), 0, 0))
fp = bpy.context.object; fp.name = "Ethan_Face"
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
arm = bpy.data.objects.new("Ethan_Rig", bpy.data.armatures.new("Ethan_Rig")); sc.collection.objects.link(arm)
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
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ethan.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "ethan.glb"), export_format="GLB")
bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "ethan.fbx"), add_leaf_bones=False,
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
    shot("face-" + n, 0, 4.75, 1.9, (700, 700))
    if n != "neutral": shot("front-" + n, 0)
tx.image = imgs["neutral"]
# wave pose: proves the skeleton moves
pb = arm.pose.bones
def turn(n, deg):   # rotate a bone around the front-back axis
    from mathutils import Matrix
    bpy.context.view_layer.update()
    h = pb[n].head.copy()
    pb[n].matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, "Y") @ Matrix.Translation(-h) @ pb[n].matrix
turn("RightUpperArm", 100); turn("RightLowerArm", 65)
tx.image = imgs["happy"]; shot("wave", 0, size=(1200, 1350))

# ---------- design sheet ----------
from PIL import ImageFont
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
sheet = Image.new("RGB", (2000, 2150), (232, 235, 240)); d = ImageDraw.Draw(sheet)
def put(n, x, y, w, label):
    im = Image.open(os.path.join(IMG, n + ".png")).convert("RGBA"); im.thumbnail((w, w * 2))
    sheet.paste(im, (x, y), im); d.text((x + w // 2, y + im.height + 10), label, font=F(28), fill=(30, 30, 40), anchor="ma")
d.text((40, 30), "ETHAN  -  design v1 (waiting for approval)", font=F(52), fill=(30, 30, 40))
for i, n in enumerate(["front", "three-quarter", "side", "back", "wave"]):
    put(n, i * 400, 110, 400, n.upper())
for i, n in enumerate(NAMES):
    put("face-" + n, (i % 4) * 500 + 50, 790 + (i // 4) * 470, 400, n.upper())
d.text((40, 1760), "OUTFIT AND COLOURS", font=F(40), fill=(30, 30, 40))
items = [("Skin", "skin"), ("Messy hair", "hair"), ("Hoodie", "hoodie"), ("Hood, pocket, cuffs", "hoodie_dark"),
         ("Zip, laces, stripes", "trim"), ("Jeans", "jeans"), ("Sneakers", "shoe"), ("Soles", "sole"),
         ("Left wristband", "band"), ("Pixel badge", "glow")]
for i, (label, k) in enumerate(items):
    x, y = 40 + (i % 5) * 392, 1840 + (i // 5) * 140
    d.rectangle([x, y, x + 80, y + 80], fill="#" + COL[k], outline=(30, 30, 40), width=2)
    d.text((x + 95, y + 10), label, font=F(22), fill=(30, 30, 40)); d.text((x + 95, y + 45), "#" + COL[k], font=F(22), fill=(90, 90, 100))
sheet.save(os.path.join(HERE, "..", "ethan-design-sheet.png"))
print("done")
