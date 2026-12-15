"""One-time asset builder: licensed photos, logo mark, original illustrative drawings.
Usage: python assets.py <logo.png> <photo-picks-folder>   (needs Pillow)"""
import io, json, sys, time, math, urllib.request
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "theme/pacific-infinite/assets/img"
logo, picks = sys.argv[1], Path(sys.argv[2])
UA = {"User-Agent": "site-image-picker/1.0 (generic)"}

PHOTOS = {  # file name: (sheet, index)
    "photo-industrial-steel-frame": ("d", 12), "photo-commercial-steel-frame": ("a", 1),
    "photo-warehouse-frame-aerial": ("a", 2),     "photo-manufacturing-hall": ("d", 2), "photo-platform-equipment-structure": ("d", 13),
    "photo-steel-erection-cranes": ("c", 23), "photo-steel-erection-site": ("d", 11),
    "photo-high-rise-steel-frame": ("a", 0),
}
credits = []
for name, (sheet, i) in PHOTOS.items():
    c = json.load(open(picks / f"{sheet}.json"))[i]
    target = OUT / f"{name}.jpg"
    if not target.exists():
        for attempt in range(5):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(c["url"], headers=UA), timeout=90).read()
                break
            except Exception as e:
                time.sleep(10 * (attempt + 1))
        else:
            raise SystemExit("download failed " + name)
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((1800, 1800))
        im.save(target, "JPEG", quality=74, optimize=True, progressive=True)
        time.sleep(2)
    credits.append(dict(file=target.name, title=c["title"][5:].rsplit(".", 1)[0], artist=c["artist"] or "Unknown", licence=c["lic"], source=c["page"]))
(OUT / "credits.json").write_text(json.dumps(credits, indent=1), encoding="utf-8")

# Logo mark: crop the "P" symbol only (the supplied wordmark spells the name differently)
src = Image.open(logo).convert("RGB")
w, h = src.size
mark = src.crop((int(w*.028), int(h*.205), int(w*.2905), int(h*.815))).convert("RGBA")
light = []
px = mark.load()
for y in range(mark.height):
    for x in range(mark.width):
        r, g, b, a = px[x, y]
        m = min(r, g, b)
        if m > 238:
            px[x, y] = (r, g, b, max(0, int((250 - m) * 255 / 12)))
mark = mark.crop(mark.getbbox())
mark.thumbnail((360, 360), Image.LANCZOS)
mark.save(OUT / "logo-mark.png", optimize=True)
inv = mark.copy(); px = inv.load()
for y in range(inv.height):
    for x in range(inv.width):
        r, g, b, a = px[x, y]
        if b > r + 25 and r < 110:          # navy/blue areas -> white for dark backgrounds
            px[x, y] = (255, 255, 255, a)
inv.save(OUT / "logo-mark-light.png", optimize=True)
icon = Image.new("RGBA", (512, 512), (255, 255, 255, 255))
m2 = mark.copy(); m2 = m2.resize((440, int(440 * m2.height / m2.width)), Image.LANCZOS)
icon.alpha_composite(m2, (36, (512 - m2.height) // 2)); icon.save(OUT / "site-icon.png", optimize=True)

# ---- Original illustrative drawings (not company work) ----
NAVY, BLUE, ORANGE = "#142B45", "#253B50", "#F28C28"
def svg(name, body, bg):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" font-family="Arial,sans-serif">'
        f'<rect width="960" height="540" fill="{bg}"/>{body}'
        f'<g><rect x="760" y="504" width="188" height="24" fill="{NAVY}" opacity=".85"/>'
        f'<text x="854" y="521" font-size="13" fill="#fff" text-anchor="middle">ILLUSTRATIVE GRAPHIC</text></g></svg>', encoding="utf-8")
def L(a, b, c, s=3, d=""):
    return f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="{c}" stroke-width="{s}" stroke-linecap="round"{d}/>'
def T(x, y, t, s=14, c=NAVY, a="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" text-anchor="{a}" {extra}>{t}</text>'
def grid(bg, c):
    return "".join(L((x, 0), (x, 540), c, 1) for x in range(0, 961, 40)) + "".join(L((0, y), (960, y), c, 1) for y in range(0, 541, 40))

def model(name, nx, ny, nz, colors, bg="#F3F5F7", line="#E3E8EE", braces=True, extra=None):
    col, beam, sec, br, plate = colors
    s = min(680 / ((nx + ny) * .87), 400 / ((nx + ny) * .5 + nz * .82))
    def P(i, j, k):
        return ((i - j) * .87 * s, (i + j) * .5 * s - k * .82 * s)
    pts = [P(i, j, k) for i in (0, nx) for j in (0, ny) for k in (0, nz)]
    ox = 480 - (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    oy = 270 - (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    def Q(i, j, k):
        p = P(i, j, k); return (p[0] + ox, p[1] + oy)
    b = grid(bg, line)
    for k in range(1, nz + 1):
        for i in range(nx):
            for t in (.33, .66):
                b += L(Q(i + t, 0, k), Q(i + t, ny, k), sec, 2)
        for i in range(nx + 1): b += L(Q(i, 0, k), Q(i, ny, k), beam, 4.5)
        for j in range(ny + 1): b += L(Q(0, j, k), Q(nx, j, k), beam, 4.5)
    if braces:
        for k in range(nz):
            b += L(Q(0, ny, k), Q(1, ny, k + 1), br, 2.5) + L(Q(1, ny, k), Q(0, ny, k + 1), br, 2.5)
            b += L(Q(nx, 0, k), Q(nx, 1, k + 1), br, 2.5) + L(Q(nx, 1, k), Q(nx, 0, k + 1), br, 2.5)
    for i in range(nx + 1):
        for j in range(ny + 1):
            b += L(Q(i, j, 0), Q(i, j, nz), col, 6)
            x, y = Q(i, j, 0); b += f'<path d="M{x-11} {y}l11 -6 11 6 -11 6z" fill="{plate}"/>'
            for k in range(1, nz + 1):
                x, y = Q(i, j, k); b += f'<rect x="{x-4:.0f}" y="{y-4:.0f}" width="8" height="8" fill="{plate}"/>'
    if extra: b += extra(Q)
    svg(name, b, bg)

model("model-structural-frame", 5, 3, 3, ("#C0392B", "#2E86C1", "#27AE60", "#8E44AD", ORANGE))
model("model-steel-framing", 4, 3, 4, ("#1F618D", "#D68910", "#7F8C8D", "#C0392B", "#17202A"))
model("model-connection-design", 3, 2, 3, ("#5D6D7E", "#16A085", "#A569BD", "#CB4335", ORANGE))
model("model-platform", 4, 2, 2, (BLUE, ORANGE, "#85929E", "#2E86C1", NAVY))
model("model-hero-wireframe", 6, 3, 2, ("#fff", "#7FB3D5", "#45627F", ORANGE, ORANGE), bg=NAVY, line="#1D3A5B")
def clash(Q):
    a, b_ = Q(0, 1.5, 1.6), Q(4, 1.5, 1.6); c = Q(2, 1.5, 1.6)
    return (L(a, b_, "#1ABC9C", 16) + f'<circle cx="{c[0]:.0f}" cy="{c[1]:.0f}" r="30" fill="#E74C3C" fill-opacity=".25" stroke="#E74C3C" stroke-width="3"/>'
            + L(c, (c[0] + 90, c[1] - 120), "#E74C3C", 2) + f'<rect x="{c[0]+90:.0f}" y="{c[1]-146:.0f}" width="210" height="34" fill="#E74C3C"/>'
            + T(c[0] + 102, c[1] - 124, "Clash: duct vs. steel beam", 14, "#fff"))
model("bim-clash-review", 4, 3, 2, ("#566573", "#85929E", "#BDC3C7", "#85929E", "#566573"), braces=False, extra=clash)

def sheet(title, num):
    return (f'<rect x="24" y="20" width="912" height="500" fill="#fff" stroke="{NAVY}" stroke-width="2"/>'
            + L((24, 466), (936, 466), NAVY, 1.5) + L((650, 466), (650, 520), NAVY, 1.5)
            + T(40, 498, title, 17) + T(664, 488, "SAMPLE DRAWING", 12) + T(664, 507, num + "  |  NOT FOR CONSTRUCTION", 12))
def dim(a, b_, label):
    horiz = a[1] == b_[1]
    out = L(a, b_, "#555", 1)
    for p in (a, b_): out += L((p[0]-5, p[1]+5), (p[0]+5, p[1]-5), "#555", 1.5)
    mx, my = (a[0]+b_[0])/2, (a[1]+b_[1])/2
    return out + (T(mx, my-6, label, 13, "#333", "middle") if horiz else T(mx-8, my, label, 13, "#333", "middle", f'transform="rotate(-90 {mx-8} {my})"'))
def rect(x, y, w, h, fill="none", c=NAVY, s=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{c}" stroke-width="{s}"/>'
def bolt(x, y):
    return f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{NAVY}" stroke-width="2"/>' + L((x-9, y), (x+9, y), ORANGE, 1) + L((x, y-9), (x, y+9), ORANGE, 1)

b = sheet("BEAM ASSEMBLY B101 - W16X31", "SD-101")
b += rect(110, 170, 700, 110) + L((110, 182), (810, 182), NAVY) + L((110, 268), (810, 268), NAVY)
for x in (126, 778):
    b += rect(x, 188, 26, 74) + "".join(bolt(x+13, y) for y in (202, 225, 248))
for x in (330, 560): b += rect(x, 182, 10, 86, "#D6DEE8")
b += dim((110, 120), (810, 120), "19'-8 1/2\"") + dim((110, 320), (335, 320), "6'-4\"") + dim((335, 320), (565, 320), "6'-8\"") + dim((565, 320), (810, 320), "6'-8 1/2\"") + dim((70, 170), (70, 280), "15 7/8\"")
b += T(110, 380, "MATERIAL LIST", 14) + "".join(T(x, 405 + 20*r, v, 12, "#333") for r, row in enumerate([("MARK", "QTY", "DESCRIPTION", "GRADE"), ("b101", "1", "W16X31 x 19'-8 1/2\"", "A992"), ("p12", "2", "PL 3/8 x 5 x 11 1/2", "A36")]) for x, v in zip((110, 230, 300, 560), row))
svg("drawing-shop-sample", b, "#E9EDF2")

b = sheet("ERECTION PLAN - LEVEL 2 FRAMING", "E-201")
xs, ys = [130, 310, 490, 670, 850], [90, 210, 330, 420]
for n, x in enumerate(xs):
    b += L((x, 62), (x, 440), "#999", 1, ' stroke-dasharray="8 5"') + f'<circle cx="{x}" cy="50" r="13" fill="#fff" stroke="{NAVY}"/>' + T(x, 55, n+1, 13, NAVY, "middle")
for n, y in enumerate(ys):
    b += L((86, y), (880, y), "#999", 1, ' stroke-dasharray="8 5"') + f'<circle cx="70" cy="{y}" r="13" fill="#fff" stroke="{NAVY}"/>' + T(70, y+5, "ABCD"[n], 13, NAVY, "middle")
for y in ys:
    for i in range(4): b += L((xs[i]+10, y), (xs[i+1]-10, y), NAVY, 4) + T(xs[i]+90, y-7, f"B{101+i}", 12, "#333", "middle")
for x in xs:
    for i in range(3): b += L((x, ys[i]+10), (x, ys[i+1]-10), NAVY, 4)
    for y in ys: b += L((x-8, y), (x+8, y), ORANGE, 5) + L((x, y-8), (x, y+8), ORANGE, 5)
for x in (190, 250, 550, 610): b += L((x, 94), (x, 206), BLUE, 1.5)
svg("drawing-erection-sample", b, "#E9EDF2")

b = sheet("BEAM TO COLUMN SHEAR CONNECTION", "DT-05")
b += rect(230, 50, 26, 390, "#D6DEE8") + rect(336, 50, 26, 390, "#D6DEE8") + rect(256, 50, 80, 390)
b += rect(372, 150, 380, 190) + L((372, 168), (752, 168), NAVY) + L((372, 322), (752, 322), NAVY)
b += rect(362, 180, 92, 130, "#FCE3C6", ORANGE) + "".join(bolt(412, y) for y in (205, 245, 285))
b += L((440, 186), (560, 92), "#555", 1) + T(566, 92, 'PL 3/8" shear tab', 15) + L((418, 285), (520, 395), "#555", 1) + T(526, 400, '(3) 3/4" dia. A325 bolts', 15)
b += L((362, 300), (170, 370), "#555", 1) + T(44, 392, "Fillet weld, both sides", 15) + dim((200, 150), (200, 340), "W18") + dim((230, 455), (362, 455), "W12 COLUMN")
svg("drawing-connection-detail", b, "#E9EDF2")
print("assets done")
