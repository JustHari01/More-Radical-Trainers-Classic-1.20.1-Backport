from pathlib import Path
import math
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCALE = 4
SIZE = 512
W = H = SIZE * SCALE

def xy(value):
    return int(round(value * SCALE))

def box(coords):
    return tuple(xy(v) for v in coords)

def polygon(points):
    return [(xy(x), xy(y)) for x, y in points]

image = Image.new("RGB", (W, H), "#10172b")
draw = ImageDraw.Draw(image)

# Low-contrast rings add texture while keeping the badge legible at small sizes.
for radius, color, width in [(218, "#172642", 3), (185, "#142139", 2), (147, "#172743", 2)]:
    draw.ellipse(box((256-radius, 256-radius, 256+radius, 256+radius)), outline=color, width=xy(width))
for angle in range(0, 360, 45):
    r1, r2 = 206, 232
    a = math.radians(angle)
    x1, y1 = 256 + math.cos(a)*r1, 256 + math.sin(a)*r1
    x2, y2 = 256 + math.cos(a)*r2, 256 + math.sin(a)*r2
    draw.line((xy(x1), xy(y1), xy(x2), xy(y2)), fill="#314664", width=xy(3))

# Six-point challenge shield.
shield = [(256, 63), (405, 125), (383, 310), (256, 437), (129, 310), (107, 125)]
draw.polygon(polygon(shield), fill="#d8c99f", outline="#f1e8d1")
inner = [(256, 79), (389, 134), (369, 301), (256, 414), (143, 301), (123, 134)]
draw.polygon(polygon(inner), fill="#17233c")
left_panel = [(256, 88), (256, 403), (154, 300), (134, 141)]
right_panel = [(256, 88), (378, 141), (358, 300), (256, 403)]
draw.polygon(polygon(left_panel), fill="#2b9d9a")
draw.polygon(polygon(right_panel), fill="#d7784b")
draw.line((xy(256), xy(95), xy(256), xy(396)), fill="#f1e8d1", width=xy(5))

# Two abstract challenger silhouettes and a central lightning mark.
for cx in (205, 307):
    draw.ellipse(box((cx-24, 169, cx+24, 217)), fill="#f5edda")
    draw.polygon(polygon([(cx-43, 235), (cx-30, 218), (cx+30, 218), (cx+43, 235), (cx+36, 286), (cx-36, 286)]), fill="#f5edda")
    draw.line(polygon([(cx-22, 242), (cx, 263), (cx+22, 242)]), fill="#17233c", width=xy(7))
bolt = [(257, 212), (231, 266), (254, 266), (242, 311), (284, 250), (260, 250), (273, 212)]
draw.polygon(polygon(bolt), fill="#ffe18a", outline="#fff4d2")
draw.line(polygon(bolt + [bolt[0]]), fill="#fff4d2", width=xy(3), joint="curve")

# Four small stars complete the icon without using franchise artwork.
for cx, cy, radius in [(104, 235, 8), (408, 231, 8), (134, 357, 6), (378, 357, 6)]:
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.44
        points.append((cx + math.cos(angle)*r, cy + math.sin(angle)*r))
    draw.polygon(polygon(points), fill="#f5e7bf")

image = image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
image.save(ROOT / "src" / "pack.png", format="PNG", optimize=True)
release = ROOT / "release"
release.mkdir(exist_ok=True)
image.save(release / "curseforge-icon.png", format="PNG", optimize=True)
print(f"Wrote 512x512 icon: {release / 'curseforge-icon.png'}")

