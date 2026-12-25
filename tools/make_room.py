"""Builds img/room.webp: the warm bedroom wall and window with the office desk in front.
Run from the project folder: python tools/make_room.py <game rooms folder>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

rooms = sys.argv[1]
W, H = 2048, 1280
child = np.asarray(Image.open(f"{rooms}/room_childhood.webp").convert("RGB")).astype(float)
office = np.asarray(Image.open(f"{rooms}/room_office.webp").convert("RGB")).astype(float)
light = office @ [0.3, 0.59, 0.11]
rng = np.random.default_rng(5)


def mask(points, soft=0.8):
    m = Image.new("L", (W, H))
    for p in points if isinstance(points[0], list) else [points]:
        ImageDraw.Draw(m).polygon(p, fill=255)
    return (np.asarray(m.filter(ImageFilter.GaussianBlur(soft))) / 255.0)[..., None]


def tint(*stops):
    """Colours a grey picture by its lightness: (lightness, (r, g, b)) stops."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(light, xs, [s[1][c] for s in stops]) for c in range(3)], -1)


INK = (52, 38, 46)
WOOD = tint((40, INK), (85, (112, 66, 52)), (130, (170, 108, 72)), (180, (214, 156, 100)), (240, (247, 219, 160)))
FLOOR = tint((40, INK), (85, (116, 70, 66)), (125, (158, 98, 78)), (170, (206, 146, 102)), (225, (246, 212, 142)))
TEAL = tint((40, INK), (85, (52, 92, 100)), (150, (104, 160, 160)), (205, (176, 214, 200)), (250, (240, 248, 232)))
WARM = np.clip(office * [1.07, 1.0, 0.88] + [6, 2, -4], 0, 255)

out = child.copy()

# Plain striped wall where the bed, shelves, drawings and box were.
stripe = np.median(child[206:232], axis=0)
stripe[1168:] = np.median(child[838:856], axis=0)[1168:]
pencil = Image.fromarray(rng.normal(128, 60, (H, W)).clip(0, 255).astype("uint8")).resize((W * 2, H * 2)).rotate(62)
pencil = pencil.filter(ImageFilter.GaussianBlur(3)).resize((W, H // 5)).resize((W, H))
grain = np.asarray(pencil).astype(float)
wall = stripe[None] + ((grain - grain.mean()) / grain.std() * 1.6)[..., None] + rng.normal(0, 1.2, (H, W, 1))
wall = wall + mask([(300, 520), (690, 520), (1010, 900), (560, 900)], 46) * np.array([16, 22, 18])
clear = mask([[(0, 700), (60, 690), (181, 224), (1166, 224), (1176, 700), (1204, 712), (1204, 846), (1560, 846), (1560, 896), (0, 1010)]], 5)
out = out * (1 - clear) + wall * clear

# Skirting board and floor.
board = child[893:937, 1100:1160].mean(axis=1)[:, None].repeat(1440, 1)
out[893:937, 120:1560] = board
floor = FLOOR.copy()

def patch(x0, y0, x1, y1, dx):
    m = mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 12)
    floor[:] = floor * (1 - m) + np.roll(FLOOR, dx, 1) * m

patch(1160, 890, 1560, 990, 330)
patch(1838, 900, 2100, 1010, 230)
patch(1545, 1172, 1700, 1262, 190)
floor_m = mask([(0, 1036), (131, 936), (2048, 936), (2048, 1280), (0, 1280)], 0.6)
out = out * (1 - floor_m) + floor * floor_m

side = mask([(0, 996), (131, 897), (131, 937), (0, 1037)], 0.6)
out = out * (1 - side) + (board[20, 0] * 0.86) * side

# Desk, coloured part by part.
def put(layer, points, soft=0.8):
    global out
    m = mask(points, soft)
    out = out * (1 - m) + layer * m

put(TEAL, [(124, 660), (1125, 660), (1125, 912), (1106, 938), (124, 938)])
put(WOOD, [(113, 641), (1135, 641), (1136, 664), (113, 664)])
put(WOOD, [(160, 908), (1108, 908), (1138, 938), (1137, 990), (1094, 990), (1092, 1246), (1070, 1246), (1068, 990),
           (192, 990), (192, 1246), (172, 1246), (167, 990), (133, 990), (130, 938)])
books = [([(243, 682), (404, 688), (402, 710), (243, 703)], (222, 116, 100)),
         ([(213, 703), (391, 717), (415, 721), (412, 735), (389, 734), (388, 741), (211, 727)], (238, 186, 86)),
         ([(228, 740), (392, 738), (393, 759), (229, 761)], (244, 232, 204)),
         ([(213, 757), (386, 769), (409, 774), (407, 787), (384, 786), (383, 794), (211, 782)], (120, 170, 112)),
         ([(189, 787), (376, 795), (374, 818), (188, 812)], (92, 150, 170)),
         ([(208, 823), (380, 816), (381, 837), (209, 843)], (244, 232, 204)),
         ([(182, 839), (365, 846), (388, 853), (386, 867), (362, 866), (362, 874), (180, 866)], (216, 128, 84)),
         ([(201, 876), (376, 869), (377, 893), (202, 898)], (244, 232, 204)),
         ([(180, 897), (378, 896), (378, 925), (179, 925)], (126, 104, 150))]
for points, colour in books:
    put(np.clip(np.clip((light / 215.0)[..., None], 0, 1.06) ** 0.8 * np.array(colour), 0, 255), points, 0.6)
put(WARM, [[(824, 689), (902, 689), (903, 757), (827, 757)], [(931, 698), (1011, 698), (1008, 774), (929, 774)],
           [(1019, 680), (1078, 684), (1071, 753), (1016, 749)]])
RED = np.clip(office * [1.55, 0.78, 0.62], 0, 255)
put(RED, [(1011, 860), (1022, 852), (1068, 852), (1079, 860), (1074, 920), (1067, 929), (1021, 929), (1014, 920)])

# A pink note over the smudged one.
note = np.roll(np.roll(np.clip(office * [1.22, 0.86, 0.74], 0, 255), 94, 0), 51, 1)
put(np.roll(TEAL, 100, 1), [(868, 774), (960, 774), (960, 868), (868, 868)], 3)
put(note, [(875, 783), (953, 783), (954, 851), (878, 851)])
put(WARM, [(443, 657), (744, 651), (750, 858), (626, 864), (640, 902), (682, 918), (678, 930), (566, 930), (566, 864), (450, 866)])
coat = np.clip(office * [0.92, 1.06, 0.82] + [2, 8, 0], 0, 255)
put(coat, [(449, 1036), (452, 880), (468, 826), (490, 800), (518, 799), (546, 812), (560, 850), (570, 930), (568, 1018),
           (530, 1024), (524, 960), (512, 902), (498, 950), (493, 1037)])

# Code on the screen.
big = Image.fromarray(np.clip(out, 0, 255).astype("uint8")).resize((W * 2, H * 2), Image.LANCZOS)
d = ImageDraw.Draw(big)
d.polygon([(944, 1364), (1438, 1356), (1444, 1660), (1128, 1666), (1106, 1630), (1070, 1600), (1012, 1597), (974, 1612), (944, 1640)], fill=(255, 250, 236))
rows = [(0, [(92, 'r'), (150, 'b')]), (1, [(70, 'b'), (110, 'g'), (60, 'y')]), (1, [(150, 'p'), (70, 'r')]),
        (2, [(120, 'g'), (90, 'b')]), (1, [(54, 'r')]), (0, [(40, 'b'), (96, 'y')])]
ink = dict(r=(208, 84, 74), b=(70, 122, 168), g=(98, 148, 92), y=(222, 162, 52), p=(128, 98, 152))
for i, (indent, words) in enumerate(rows):
    x, y = 978 + indent * 44, 1392 + i * 38
    for length, c in words:
        pts = [(x + t, y + rng.normal(0, 1.2)) for t in range(0, length + 1, 12)]
        if x + length < 1420:
            d.line(pts, fill=ink[c], width=9, joint="curve")
            for p in (pts[0], pts[-1]):
                d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=ink[c])
        x += length + 26


def shape(points, fill, width=5):
    d.polygon(points, fill=fill)
    d.line(points + points[:2], fill=INK, width=width, joint="curve")


def desk(x, y):  # board coordinates (0..1, 0..1) to the desk top, seen from the front
    return (1722 + x * 250 + (1 - y) * 26, 1822 + y * 46)


wood = np.asarray(big)[1826:1866, 1500:1640].mean(axis=(0, 1)).astype(int)
d.polygon([(1690, 1828), (1980, 1826), (1980, 1866), (1690, 1868)], fill=tuple(int(c) for c in wood))
d.line([(1730, 1846), (1706, 1852), (1684, 1866)], fill=(86, 52, 50), width=6, joint="curve")
d.polygon([(1716, 1876), (1986, 1874), (2004, 1866), (1980, 1862)], fill=(150, 92, 66))
shape([desk(0, 0), desk(1, 0), desk(1, 1), desk(0, 1), (desk(0, 1)[0], 1876), (desk(1, 1)[0], 1876), desk(1, 1), desk(0, 1)], (62, 116, 96))
for k in range(9):
    a, b = desk(0.05 + k * 0.1, 0.95), desk(0.09 + k * 0.1, 0.1)
    d.line([a, b], fill=(78, 136, 110), width=3)
shape([desk(0.5, 0.14), desk(0.86, 0.14), desk(0.86, 0.8), desk(0.5, 0.8)], (206, 208, 204), 4)
shape([desk(-0.03, 0.34), desk(0.1, 0.34), desk(0.1, 0.72), desk(-0.03, 0.72)], (206, 208, 204), 4)
for k in range(13):
    for edge in (0.05, 0.93):
        x, y = desk(0.14 + k * 0.066, edge)
        d.ellipse([x - 3, y - 2, x + 3, y + 3], fill=(236, 196, 92))
x, y = desk(0.28, 0.45)
for r, c in ((22, (240, 150, 110)), (11, (232, 70, 58)), (4, (255, 236, 200))):
    d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=c)
out = np.asarray(big.resize((W, H), Image.LANCZOS)).astype(float)

# The toy box and the toy train stand on the floor again, a little lower.
def move(points, dy, shadow):
    global out
    s = mask([(x, y + dy) for x, y in shadow], 12)
    out = out * (1 - s * 0.42) + np.array(INK) * s * 0.42
    m = np.roll(mask(points, 0.8), dy, 0)
    out = out * (1 - m) + np.roll(child, dy, 0) * m

move([(1186, 1120), (1188, 968), (1171, 965), (1190, 934), (1262, 902), (1243, 868), (1482, 860), (1497, 896), (1525, 921),
      (1498, 942), (1497, 1083), (1432, 1129)], 52, [(1190, 1090), (1500, 1060), (1590, 1098), (1470, 1140), (1190, 1130)])
def disc(x, y, r):
    return [(x + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 6.28, 28)]

train = [[(1526, 1100), (1526, 1070), (1545, 1058), (1547, 1022), (1536, 1019), (1536, 1004), (1590, 1004), (1590, 1019),
          (1578, 1024), (1576, 1058), (1608, 1058), (1608, 1016), (1597, 1014), (1609, 991), (1680, 991), (1691, 1014),
          (1678, 1016), (1678, 1131), (1530, 1131)],
         [(1704, 1080), (1722, 1068), (1743, 1030), (1768, 1066), (1818, 1071), (1807, 1137), (1705, 1137)],
         [(1839, 1090), (1853, 1077), (1950, 1077), (1950, 1112), (1938, 1136), (1840, 1136)], disc(1789, 1058, 20),
         [(1517, 1156), (1968, 1156), (1968, 1191), (1517, 1191)],
         [(1676, 1121), (1706, 1124), (1706, 1129), (1676, 1126)], [(1810, 1126), (1840, 1117), (1840, 1122), (1810, 1131)]]
train += [disc(x, 1149, 19) for x in (1551, 1589, 1730, 1785, 1865, 1915)] + [disc(1644, 1142, 27)]
move(train, 30, [(1520, 1180), (1960, 1180), (1990, 1206), (1540, 1206)])

Image.fromarray(np.clip(out, 0, 255).astype("uint8")).save("img/room.webp", quality=88, method=6)
