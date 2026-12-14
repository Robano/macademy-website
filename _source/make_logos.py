"""Build normalised client logos for the case-study logo states.

Each output SVG in images/logos/ has the same shape:
  <svg viewBox="..."><g class="lg-sym">…symbol paths…</g><g class="lg-word">…wordmark paths…</g></svg>
Every path carries its own fill colour; CSS swaps colours for the mono/reversed states and
animates the two groups for the animated version. Supplied vector files are used where we have
them; the rest are traced from the best logo images on the site (replace when vectors arrive).

Run from the repo root:  python3 _source/make_logos.py
"""
import io, os, re, sys
from PIL import Image
import vtracer
from svgelements import SVG, Path, Shape, Color

UP = "/mnt/user-data/uploads/"
ORIG = "images/orig/"
OUT = "images/logos/"
os.makedirs(OUT, exist_ok=True)


def hexcol(c):
    return "#%02x%02x%02x" % (c.red, c.green, c.blue)


def nearest(hx, palette):
    r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    return min(palette, key=lambda p: (int(p[1:3], 16) - r) ** 2 + (int(p[3:5], 16) - g) ** 2 + (int(p[5:7], 16) - b) ** 2)


def shapes_from_svg_text(text):
    """Yield (d, fill_hex, bbox) for every filled shape, with transforms applied."""
    svg = SVG.parse(io.StringIO(text), reify=True)
    for el in svg.elements():
        if not isinstance(el, Shape) or not el.values.get("visibility", "visible") == "visible":
            continue
        if el.values.get("display") == "none":
            continue
        p = Path(el)
        p.reify()
        if not len(p):
            continue
        fill = el.fill
        if fill is None or fill.value is None:
            continue
        bb = p.bbox()
        if not bb:
            continue
        yield p.d(), hexcol(fill), bb


def write(name, sym, word, pad=0.02):
    """sym/word: lists of (d, fill, bbox)."""
    allp = sym + word
    x0 = min(b[2][0] for b in allp); y0 = min(b[2][1] for b in allp)
    x1 = max(b[2][2] for b in allp); y1 = max(b[2][3] for b in allp)
    w, h = x1 - x0, y1 - y0
    p = max(w, h) * pad
    vb = f"{x0 - p:.1f} {y0 - p:.1f} {w + 2 * p:.1f} {h + 2 * p:.1f}"
    sb = None
    if sym:
        sx0 = min(b[2][0] for b in sym); sy0 = min(b[2][1] for b in sym)
        sx1 = max(b[2][2] for b in sym); sy1 = max(b[2][3] for b in sym)
        sp = max(sx1 - sx0, sy1 - sy0) * pad
        sb = f"{sx0 - sp:.1f} {sy0 - sp:.1f} {sx1 - sx0 + 2 * sp:.1f} {sy1 - sy0 + 2 * sp:.1f}"
    dp = 0 if w > 1000 else 1 if w > 100 else 2
    rnd = lambda d: re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.{dp}f}".rstrip("0").rstrip(".") if dp else str(round(float(m.group()))), d)
    def g(cls, items):
        if not items: return ""
        items = [(rnd(d), f, b) for d, f, b in items]
        paths = "".join(f'<path d="{d}" fill="{f}"/>' for d, f, _ in items)
        return f'<g class="{cls}">{paths}</g>'
    attrs = f' data-sym-viewbox="{sb}"' if sb else ""
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{attrs}>{g("lg-sym", sym)}{g("lg-word", word)}</svg>\n'
    open(OUT + name + ".svg", "w").write(svg)
    print(f"{name}: {len(sym)} symbol + {len(word)} wordmark shapes, viewBox {vb}")


def trace(img, scale=4, colormode="color", mode="spline", palette=None, bg="#ffffff", **kw):
    """Flatten on white, upscale, trace, snap colours to the palette, drop the background."""
    im = Image.open(img).convert("RGBA")
    base = Image.new("RGBA", im.size, bg); base.alpha_composite(im); im = base.convert("RGB")
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    if colormode == "binary":   # threshold to pure black and white, then trace as colour
        im = im.convert("L").point(lambda v: 0 if v < 170 else 255).convert("RGB")
    buf = io.BytesIO(); im.save(buf, "PNG")
    cfg = vtracer.Config()
    cfg.hierarchical = "cutout"; cfg.mode = mode
    cfg.filter_speckle = kw.get("speckle", 8); cfg.color_precision = kw.get("cp", 6)
    cfg.layer_difference = kw.get("ld", 24); cfg.corner_threshold = kw.get("corner", 60)
    cfg.length_threshold = 4.0; cfg.splice_threshold = 45; cfg.path_precision = 3
    svg = vtracer.convert_bytes(buf.getvalue(), cfg, "png")
    out = []
    for d, f, bb in shapes_from_svg_text(svg):
        if palette:
            f = nearest(f, palette + ["#ffffff"])
        if f == "#ffffff" or f == bg:
            continue
        out.append((d, f, bb))
    return out


def shift(d, dx, dy, k=1.0):
    """Scale path d by k about the origin, then translate by dx,dy. Returns (d, bbox)."""
    from svgelements import Matrix
    p = Path(d) * Matrix(f"scale({k}) ") * Matrix(f"translate({dx},{dy})")
    p.reify()
    return p.d(), p.bbox()


def split(shapes, test):
    sym = [s for s in shapes if test(s[2])]
    word = [s for s in shapes if not test(s[2])]
    return sym, word


def centre(bb):
    return (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2


# ---------- supplied vectors ----------
def eps_shapes(path):
    """Read the Illustrator EPS drawing section: mo/li/cv/cp paths filled with f, cmyk/devn colours.
    The page is set up with '1 -1 scale', so coordinates are already y-down like SVG."""
    txt = open(path, "rb").read().decode("latin-1")
    body = txt[txt.index("%%EndPageSetup"):]
    end = body.find("%AI9_PrivateDataBegin")
    body = body[:end if end > 0 else len(body)]
    stack, d, out, col = [], [], [], "#000000"
    for tok in re.findall(r"[-+]?\d*\.?\d+(?:e[-+]?\d+)?|[A-Za-z_]+", body):
        if re.match(r"^[-+]?\d*\.?\d+", tok):
            stack.append(float(tok)); continue
        if tok == "mo" and len(stack) >= 2: d.append(f"M{stack[-2]:.3f} {stack[-1]:.3f}")
        elif tok == "li" and len(stack) >= 2: d.append(f"L{stack[-2]:.3f} {stack[-1]:.3f}")
        elif tok == "cv" and len(stack) >= 6: d.append("C" + " ".join(f"{v:.3f}" for v in stack[-6:]))
        elif tok == "cp": d.append("Z")
        elif tok in ("cmyk", "devn") and len(stack) >= 4:
            c, m, y, k = stack[-4:]
            col = "#%02x%02x%02x" % tuple(round(255 * (1 - v) * (1 - k)) for v in (c, m, y))
        elif tok == "rgb" and len(stack) >= 3:
            col = "#%02x%02x%02x" % tuple(round(255 * v) for v in stack[-3:])
        elif tok in ("f", "F"):
            if d:
                dd = " ".join(d)
                p = Path(dd); bb = p.bbox()
                if bb and not dd.startswith("M0.000 0.000 L0.000"):
                    out.append((dd, col, bb))
            d = []
        elif tok in ("np", "clp", "n"):
            d = []
        stack = [] if tok not in () else stack
    return out

def dcx():
    txt = open(UP + "11da0e5f-DCX_Logo_RGB_K.svg").read()
    # keep only the flat "Touch" artwork
    i = txt.index('<g id="Touch">'); j = txt.index('<g id="Blend"')
    head = txt[:txt.index("<g")]
    shapes = list(shapes_from_svg_text(head + txt[i:j] + "</svg>"))
    write("dcx", *split(shapes, lambda bb: bb[0] > 125))


def otivo():
    """Supplied SVG (Otivo_logo_v_RGB_k): blue ring with red swoosh, dark wordmark."""
    txt = open(UP + "b437b061-Otivo_logo_v_RGB_k.svg").read()
    shapes = list(shapes_from_svg_text(txt))
    sym = [s for s in shapes if s[2][3] < 360]
    word = [s for s in shapes if s[2][3] >= 360]
    write("otivo", sym, word)
    # single-colour versions use the official black-and-white artwork, which separates the ring and swoosh
    bw = list(shapes_from_svg_text(open(UP + "1afb56fe-Otivo_logo_v_B_W_k.svg").read()))
    write("otivo-mono", [(d, "#111111", bb) for d, f, bb in bw if bb[3] < 360],
          [(d, "#111111", bb) for d, f, bb in bw if bb[3] >= 360])


def aev():
    """Supplied AEV_logo.ai (PDF inside): vehicle-front symbol stacked over the 'Applied EV' wordmark."""
    import subprocess
    subprocess.run(["pdftocairo", "-svg", UP + "b6e3aa88-AEV_logo.ai", "/tmp/aev_logo.svg"], check=True)
    shapes = list(shapes_from_svg_text(open("/tmp/aev_logo.svg").read()))
    sym = [(d, "#ff0000", bb) for d, f, bb in shapes if bb[1] < 1200 and bb[0] < 1600]
    word = [(d, bb) for d, f, bb in shapes if 1500 < bb[1] < 1800 and bb[0] < 1900]
    sx0, sy0, sx1, sy1 = 931, 1005, 1521, 1148      # symbol box
    wx0, wy0, wx1, wy1 = 1034, 1559, 1854, 1733     # wordmark box
    k = (sx1 - sx0) * 0.9 / (wx1 - wx0)
    dx = (sx0 + sx1) / 2 - (wx0 + wx1) / 2 * k
    dy = sy1 + 70 - wy0 * k
    out = []
    for d, bb in word:
        nd, nbb = shift(d, dx, dy, k)
        out.append((nd, "#111111", nbb))
    write("applied-ev", sym, out)


def athena():
    """Supplied EPS (Athena_logo_HL_RGB_hori_k); CMYK colours snapped to the brand palette."""
    shapes = eps_shapes(UP + "eb71350f-Athena_logo_HL_RGB_hori_k.eps")
    pal = ["#ee2393", "#ed1f25", "#b31f23", "#231f20"]
    shapes = [(d, nearest(f, pal), bb) for d, f, bb in shapes]
    sym, word = split(shapes, lambda bb: bb[2] < 200)
    write("athena", sym, word)


def cover_genius():
    """Supplied EPS (CG_logo_RGB_k_hori)."""
    shapes = eps_shapes(UP + "7e3127a0-CG_logo_RGB_k_hori.eps")
    shapes = [(d, "#ffe700" if f == "#f9f503" else "#1c1c1c", bb) for d, f, bb in shapes]
    sym, word = split(shapes, lambda bb: bb[2] < 24)
    write("cover-genius", sym, word)


def crunchwork():
    """Supplied SVG (CW_logo_hor_RGB_k)."""
    shapes = list(shapes_from_svg_text(open(UP + "c9075447-CW_logo_hor_RGB_k.svg").read()))
    sym, word = split(shapes, lambda bb: bb[2] < 210)
    write("codafication", sym, word)


def hudson():
    """Supplied EPS (Hudson_logo_4c); the EPS CMYK converts poorly, so use the screen teal."""
    shapes = eps_shapes(UP + "9f0349da-Hudson_logo_4c.eps")
    write("hudson", [], [(d, "#00a3a6", bb) for d, f, bb in shapes])


def alpha_indigo():
    """Supplied EPS (AI_logo_hor_RGB_k)."""
    shapes = eps_shapes(UP + "bfbfa5fa-AI_logo_hor_RGB_k.eps")
    sym, word = split(shapes, lambda bb: bb[2] < 45)
    # EPS colours are CMYK approximations: snap to the brand colours from the colour artwork
    cmap = {"#ff0aff": "#e81090", "#5effff": "#30c0f0", "#1931ff": "#3048a0", "#5cffff": "#3048a0"}
    sym = [(d, cmap.get(f, f), bb) for d, f, bb in sym]
    write("alpha-indigo", sym, [(d, "#2b2b2b", bb) for d, f, bb in word])


def task():
    """Supplied EPS (TASK_logo_RGB is a sheet of colourways): the black-and-grey tag, top right.
    Symbol = the tag frame and the T-A-S-K initials; wordmark = the rest of 'The After School Klub'."""
    shapes = [x for x in eps_shapes(UP + "5d5fec94-TASK_logo_RGB.eps")
              if x[2][0] >= 570 and x[2][3] <= 280 and x[1] != "#ffffff"]
    sym = [(d, "#111111", bb) for d, f, bb in shapes if f in ("#000000", "#141618")]
    word = [(d, "#58595b", bb) for d, f, bb in shapes if f not in ("#000000", "#141618")]
    write("task", sym, word)


def rental_cover():
    """Supplied EPS (RC_COM_logo_RGB_k_hori); blue sampled from the brand artwork."""
    shapes = eps_shapes(UP + "4f26af43-RC_COM_logo_RGB_k_hori.eps")
    sym = [(d, "#478dca", bb) for d, f, bb in shapes if f != "#000000"]
    word = [(d, "#1c1c1c", bb) for d, f, bb in shapes if f == "#000000"]
    write("rental-cover", sym, word)


def xcover():
    """Traced from the Cover Genius logo-suite artwork (no vector supplied yet)."""
    im = Image.open(ORIG + "cover-genius-logo-03.webp").convert("RGBA").crop((120, 770, 480, 1010))
    base = Image.new("RGBA", im.size, (51, 51, 51, 255)); base.alpha_composite(im)
    rgb = base.convert("RGB")
    # make the dark background white so the tracer drops it; keep yellow and turn white text black
    px = rgb.load()
    for y in range(rgb.height):
        for x in range(rgb.width):
            r, g, b = px[x, y]
            if b < 120 and r > 150: px[x, y] = (250, 232, 10)          # yellow X
            elif r > 150 and g > 150 and b > 150: px[x, y] = (0, 0, 0)  # white text
            else: px[x, y] = (255, 255, 255)
    rgb.save("/tmp/xc_clean.png")
    shapes = trace("/tmp/xc_clean.png", scale=6, mode="polygon", palette=["#000000", "#fae80a"], corner=80)
    sym = [(d, "#ffe700", bb) for d, f, bb in shapes if f == "#fae80a"]
    word = [(d, "#1c1c1c", bb) for d, f, bb in shapes if f == "#000000"]
    write("xcover", sym, word)


def hudson_versions():
    """Supplied EPS: the strapline version and the version for Chinese audiences."""
    for f, name in [("eba40b0d-Hudson_logo_SL_4c.eps", "hudson-sl"), ("56036ea2-Hudson_logo_China_4c.eps", "hudson-china")]:
        write(name, [], [(d, "#00a3a6", bb) for d, f2, bb in eps_shapes(UP + f)])


if __name__ == "__main__":
    which = sys.argv[1:] or ["dcx", "otivo", "aev", "athena", "cover_genius", "crunchwork", "hudson", "hudson_versions", "alpha_indigo", "task", "rental_cover", "xcover"]
    for w in which:
        globals()[w]()
