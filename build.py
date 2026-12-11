"""Builds the M | Academy static site from _source/content.json (pulled from the old Squarespace site).

Run:  python3 build.py      (from this folder; no dependencies)
Edit: page text lives in _source/content.json; layout and extra copy live in this file.
"""
import os, re, json, html
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "macademy.com.au"
CONTACT_EMAIL = "rob@macademy.com.au"   # <-- add the contact email address here, e.g. "name@macademy.com.au"
CONTACT_PHONE = ""   # <-- optional phone number

SRC = json.load(open(os.path.join(ROOT, "_source/content.json")))
CDN = SRC["cdn"]
URLMAP = json.load(open(os.path.join(ROOT, "_source/url_map.json")))       # full CDN url -> file name
DIMS = json.load(open(os.path.join(ROOT, "images/orig/_dims.json")))        # file name -> [w, h] (original)


def img_name(url):
    url = (url or "").split("?")[0]
    if url in URLMAP:
        return URLMAP[url]
    if not url.startswith("http"):
        return URLMAP.get(CDN + url)
    return None


def img_tag(url_or_name, alt="", cls="", eager=False, r="{R}"):
    name = url_or_name if url_or_name.endswith(".webp") and "/" not in url_or_name else img_name(url_or_name)
    if not name:
        return ""
    w, h = DIMS.get(name, [0, 0])
    s = min(1, 2000 / max(w, h)) if w else 1
    wh = f' width="{round(w * s)}" height="{round(h * s)}"' if w else ""
    c = f' class="{cls}"' if cls else ""
    lazy = "" if eager else ' loading="lazy" decoding="async"'
    return f'<img src="{r}images/orig/{name}" alt="{html.escape(alt, quote=True)}"{wh}{c}{lazy}>'


# ---------- HTML cleaning: keep only simple, semantic markup from Squarespace blocks ----------
class Cleaner(HTMLParser):
    KEEP = {"p", "h1", "h2", "h3", "h4", "strong", "b", "em", "i", "a", "br", "ul", "ol", "li", "blockquote"}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []
    def handle_starttag(self, tag, attrs):
        if tag not in self.KEEP: return
        if tag == "a":
            href = dict(attrs).get("href", "") or ""
            href = href.split("?")[0]
            ext = href.startswith("http")
            self.out.append(f'<a href="{html.escape(href, quote=True)}"' + (' rel="noopener"' if ext else "") + ">")
        elif tag == "br": self.out.append("<br>")
        else: self.out.append(f"<{tag}>")
    def handle_endtag(self, tag):
        if tag in self.KEEP and tag != "br": self.out.append(f"</{tag}>")
    def handle_data(self, data): self.out.append(html.escape(data, quote=False))

def clean(h):
    c = Cleaner(); c.feed(h); s = "".join(c.out)
    s = re.sub(r"<(strong|b|em|i)>\s*</\1>", "", s)
    s = re.sub(r"<p>\s*</p>", "", s)
    return s.strip()

def strip_tags(h): return html.unescape(re.sub(r"<[^>]+>", "", h)).strip()


MARK = """<svg class="mark" viewBox="0 0 722 390" aria-hidden="true">
<g class="p-dark"><polygon points="0,130 112,0 112,260 0,390"/><polygon points="122,0 234,130 234,390 122,260"/>
<polygon points="244,130 356,0 356,260 244,390"/><polygon points="366,0 478,130 478,390 366,260"/></g>
<g class="p-light"><polygon points="488,130 600,0 600,260 488,390"/><polygon points="610,0 722,130 722,390 610,260"/></g></svg>"""

FOOTER_LINKS = [
    ("Recent projects", "work/"), ("About us", ""), ("Why choose us", "why-us/"),
    ("Our founder", "our-founder/"), ("Our digital strategist", "our-digital-strategist/"),
    ("Testimonials", "testimonials/"), ("Contact", "contact-us/"),
]
PAGES_BUILT = []


def page(slug, title, body, *, nav_active=None, header_over=False, description="", og_image="hero-home"):
    depth = slug.count("/") + (1 if slug else 0)
    r = "../" * depth
    def href(p): return (r + p) or "./"
    nav = "".join(f'<a href="{href(p)}"{" aria-current=\"page\"" if nav_active == k else ""}>{k}</a>'
                  for k, p in (("We", ""), ("Work", "work/")))
    foot = "".join(f'<a href="{href(p)}">{t}</a>' for t, p in FOOTER_LINKS)
    full_title = f"{title} — M | Academy" if title else "M | Academy — Words. Pictures. Brands."
    desc = description or "Sydney-based brand consultancy creating new brands and resuscitating old ones."
    og = og_image if og_image.endswith(".webp") else "athena-t-shirt-02-mhfap.webp"
    doc = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="https://{DOMAIN}/{slug + '/' if slug else ''}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(full_title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="https://{DOMAIN}/images/orig/{og}">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header{' over' if header_over else ''}">
  <a class="brand" href="{href('')}" aria-label="M | Academy home">{MARK}<span class="word">M<i></i>Academy</span></a>
  <span class="tagline">Words. Pictures. Brands.</span>
  <nav class="nav" aria-label="Main">{nav}</nav>
</header>
<main id="main">
{body.replace('{R}', r)}
</main>
<footer class="site-footer">
  <div class="wrap">
    <nav aria-label="Footer">{foot}</nav>
    <small>© M | Academy PTY LTD &nbsp;|&nbsp; ACN 667 847 967</small>
  </div>
</footer>
</body>
</html>
"""
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(doc)
    PAGES_BUILT.append(slug)


def blocks(slug): return SRC["pages"][slug]["blocks"]

# ======================= HOME =======================
CLIENT_NAMES = ["Alpha Indigo", "ALDI", "Arena", "Athena", "Codafication", "Cover Genius", "CP", "Crunchwork",
                "Design for Deviants", "Royal Ace Handball League", "Fireglow", "Foxtel", "Greenr", "Hudson",
                "Lifestyle", "Napoleonic", "Orange Line", "Otivo", "Rental Cover", "Simon Says", "Sokkah Aid",
                "Strip Tees", "Sydney FC", "Talking2Morrow", "TASK", "Telstra", "Tomorrows", "UNSW", "Urban Grow",
                "XCover"]
clients = SRC["galleries"]["clients"]
CLIENT_FILES = ["alpha-indigo","aldi","arena","athena","codafication","cover-genius","cp","crunchwork","design-for-deviants",
                "royal-ace","fireglow","foxtel","greenr","hudson","lifestyle","napoleonic","orange-line","otivo","rental-cover",
                "simon-says","sokkah-aid","strip-tees","sydney-fc","talking2morrow","task","telstra","tomorrows","unsw","urban-grow","xcover"]
def logo_li(i):
    from PIL import Image
    w, h = Image.open(os.path.join(ROOT, f"images/clients/{CLIENT_FILES[i]}.png")).size
    return f'<li><img src="{{R}}images/clients/{CLIENT_FILES[i]}.png" alt="{CLIENT_NAMES[i]}" width="{w}" height="{h}" loading="lazy"></li>'
logos = "".join(logo_li(i) for i in range(len(CLIENT_FILES)))
SPECIALTIES = ["Advertising", "Brand strategy", "Brand identity + Logo design", "Copywriting", "Digital",
               "Design", "Interiors", "Magazine + Book design", "Retail design", "Tone of voice", "Merchandise"]
home = f"""
<section class="hero home" aria-label="Introduction">
  <div class="wrap"><h1>Based in Sydney, Australia, we specialise in creating new brands, and resuscitating old ones.</h1></div>
</section>
<section>
  <div class="wrap split">
    <h2 class="serif-title">What we do.</h2>
    <div>
      <p class="lead">The secret to our success is being able to unlock — then translate the <em>essence</em> of a brand into how a business <strong>looks</strong> and <strong>sounds</strong>.</p>
      <p>We do this by being experts at understanding and creating visual languages from working for over 25 years in advertising, television, retail, merchandise, publishing, and new technology.</p>
      <p>Along the way we’ve won several major awards including <em>Australian Designer Of The Year</em>, however our true measure of success is being able to positively transform our clients’ brands by getting to the heart of <strong>WHO</strong> they are, <strong>WHAT</strong> they do, and <strong>WHY</strong> they do it.</p>
      <h3 class="label" style="margin-top:2em">Our specialties include:</h3>
      <ul class="specialties">{''.join(f'<li>{s}</li>' for s in SPECIALTIES)}</ul>
    </div>
  </div>
</section>
<section class="clients">
  <div class="wrap">
    <h2 class="label">Our clients</h2>
    <ul class="logo-grid">{logos}</ul>
  </div>
</section>"""
page("", "", home, nav_active="We", header_over=True)

# ======================= CASE STUDIES =======================
CASES = [
    # slug, gallery, label, card text (work page), colour, work image, listed on /work
    ("athena-case-study", "athena", "Athena brand launch",
     "We designed a new identity and accompanying visual language for Australia’s newest home loan lender <em>Athena</em>.",
     "#f84ba0", "1567417372124-XJRJKMYOY2ELBQ35E9V2/Athena_OOH_Bus_Wrap.png", True),
    ("cover-genius-case-study", "cover-genius", "Cover Genius brand refresh",
     "We developed a new brand strategy, then revamped the entire global identity for the international insurance powerhouse <em>Cover Genius</em>.",
     "#ffff00", "1567562749840-N5IRO37T3IZ0WSCYJ58E/Cover_Genius_Brochure_06.png", True),
    ("codafication", "codafication-gallery", "Codafication brand strategy",
     "Not only did we unleash a new brand strategy, we developed a new identity, tone of voice, and go-to-market strategy for <em>Codafication’s</em> latest product offering <em>Crunchwork</em>.",
     "#ffff00", "1618977655958-B0UIWYLC7SRBLH4VX2JY/CrunchworkLaunch-104-1536x1025.jpg", True),
    ("hudson-case-study", "hudson-rebrand", "Hudson brand refresh",
     "We overhauled <em>Hudson</em>’s entire global brand, bringing them firmly into the 21st century.",
     "#01b0b0", "1567420285858-SDUAFHTY9X25OMYZEY7K/Hudson_Logo_02.png", True),
    ("alpha-indigo-case-study", "alpha-indigo", "Alpha Indigo brand launch",
     "We established a new brand structure, then created a unique identity for the artificial intelligence agency <em>Alpha Indigo</em>.",
     "#00c8f8", "1567717485749-7M0LTFQ1T1DDIUWILAL8/AI_brand_05.png", True),
    ("otivo-case-study", "otivo", "Otivo rebrand",
     "We created a new brand strategy, new name, tone of voice and visual language for <em>Otivo</em> — Australia’s fastest-growing Financial Advice firm.",
     "#0064ff", "1f069409-5e85-48d6-8d03-cb01e15869cc/Phone_01.jpg", True),
    ("task-case-study", "task", "TASK brand and website",
     "We created a new brand, tone of voice and website for <em>The After School Klub</em>.",
     "#02db00", "1568076099798-9ZRNEA9977GQNFGTR4FA/TASK_web_01.png", False),
    ("strip-tees-case-study", "strip-tees", "Strip Tees brand launch",
     "We created a name, identity and an entire suite of products for the football fashion label <em>Strip Tees</em>.",
     "#ff0100", "1568179429132-0U6I2MPUHOB7709MUDJM/Bresciano_Still_Standing_09.jpg", False),
]


DARK = {"#ff0100", "#0064ff"}

def case_body(slug, gallery, label, colour):
    bl = blocks(slug)
    intro, sections, quotes = "", [], []
    for b in bl:
        if b["t"] == "html":
            h = clean(b["v"])
            m = re.match(r"^<h1>(.*?)</h1>(.*)$", h, re.S)
            if m and not intro:
                intro = re.sub(r"</?(strong|b)>", "", m.group(1)); h = m.group(2).strip()
            if h: sections.append(h)
        elif b["t"] == "quote":
            q = b["v"].split("#block-")[0].strip()
            parts = re.split(r"\n\s*—\s*", q, maxsplit=1)
            quotes.append((parts[0].strip().strip("“”\" "), parts[1].strip().lstrip("​") if len(parts) > 1 else ""))
    body = "\n".join(sections)
    body = re.sub(r"<h3>(.*?)</h3>", lambda m: f'<h2>{re.sub("</?(strong|b)>", "", m.group(1))}</h2>', body, flags=re.S)
    qhtml = "".join(f'<figure class="quote"><blockquote>“{html.escape(q)}”</blockquote>'
                    f'{f"<figcaption>— {html.escape(w)}</figcaption>" if w else ""}</figure>' for q, w in quotes)
    figs = []
    for it in SRC["galleries"][gallery]:
        t = (it.get("title") or "").strip(); cap = clean(it.get("body") or it.get("excerpt") or "")
        alt = strip_tags(cap)[:140] or t or label
        tag = img_tag(it["assetUrl"], alt)
        if not tag: continue
        fc = (f'<figcaption>{f"<p class=label>{html.escape(t)}</p>" if t else ""}{cap}</figcaption>' if (t or cap) else "")
        figs.append(f"<figure>{tag}{fc}</figure>")
    return f"""
<section class="case-head{' on-dark' if colour in DARK else ''}" style="--c:{colour}">
  <div class="wrap narrow"><p class="label">{label}</p><h1>{intro}</h1></div>
</section>
<section style="padding-top:clamp(48px,6vw,80px)">
  <div class="wrap narrow prose">{body}
  {f'<div class="quotes">{qhtml}</div>' if qhtml else ''}
  </div>
</section>
<section class="gallery{' grid' if gallery == 'strip-tees' else ''}" style="padding-top:0">
  <div class="wrap">{''.join(figs)}</div>
  <div class="wrap narrow back"><a class="btn" href="{{R}}work/">Back to work</a></div>
</section>"""


for slug, gal, label, card, colour, wimg, listed in CASES:
    intro_text = strip_tags(clean(next(b["v"] for b in blocks(slug) if b["t"] == "html")))
    first_img = img_name(SRC["galleries"][gal][0]["assetUrl"]) or "athena-t-shirt-02-mhfap.webp"
    page(slug, label, case_body(slug, gal, label, colour), nav_active="Work",
         description=intro_text[:155], og_image=first_img)

# ======================= WORK =======================
items = []
for slug, gal, label, card, colour, wimg, listed in CASES:
    if not listed: continue
    items.append(f'<article class="case"><div><p class="label">{label}</p><h2>{card}</h2>'
                 f'<a class="btn" href="{{R}}{slug}/">Read more</a></div>'
                 f'<a class="media" href="{{R}}{slug}/" tabindex="-1" aria-hidden="true">{img_tag(CDN + wimg, "")}</a></article>')
work = f"""
<section class="hero work" aria-label="Introduction">
  <div class="wrap"><h1>Words.<br>Pictures.<br>Brands.</h1></div>
</section>
<section><div class="wrap">{'<hr class="rule">'.join(items)}</div></section>"""
page("work", "Work", work, nav_active="Work", header_over=True,
     description="Recent brand launches and refreshes by M | Academy: Athena, Cover Genius, Codafication, Hudson, Alpha Indigo and Otivo.",
     og_image="cover-genius-brand-07-e3myp.webp")

# ======================= SIMPLE PAGES =======================
def simple(slug, label, colour, extra_top=""):
    bl = blocks(slug); title, parts = "", []
    for b in bl:
        if b["t"] == "html":
            h = clean(b["v"])
            m = re.match(r"^<h1>(.*?)</h1>(.*)$", h, re.S)
            if m and not title: title = re.sub(r"</?(strong|b)>", "", m.group(1)); h = m.group(2).strip()
            if h: parts.append(h)
    body = "\n".join(parts)
    body = re.sub(r"<h2>(.*?)</h2>", r'<p class="lead">\1</p>', body, flags=re.S)
    return title, body

t, b = simple("why-us", "Why choose us", "#90d4bb")
b = b.replace("<strong>FOCUS</strong>", '<strong class="focus-word">FOCUS</strong>')
page("why-us", "Why choose us", f"""
<section class="case-head" style="--c:#90d4bb"><div class="wrap narrow"><p class="label">Why choose us</p><h1>{t}</h1></div></section>
<section><div class="wrap narrow prose focus">{b}</div></section>""", description="Why a boutique brand consultancy delivers big results: focus.")

t, b = simple("our-founder", "Our founder", "#90d4bb")
page("our-founder", "Our founder", f"""
<section class="case-head" style="--c:#90d4bb"><div class="wrap narrow"><p class="label">Our founder · Rob Morrison</p><h1>{t}</h1></div></section>
<section><div class="wrap founder">
  <div class="portrait">{img_tag('headshot-05a.webp', 'Rob Morrison, founder of M | Academy')}</div>
  <div class="prose">{b}</div>
</div></section>""", description="Rob Morrison, founder of M | Academy, has over 25 years of experience with brands including Apple, Nike, Vodafone and Foxtel.",
     og_image="headshot-05a.webp")

t, b = simple("our-digital-strategist", "Our digital strategist", "#90d4bb")
b = b.replace("where she up the digital", "where she set up the digital")
t = t.replace("Lisa Romano: Digital strategist", "Lisa Romano")
page("our-digital-strategist", "Our digital strategist", f"""
<section class="case-head" style="--c:#90d4bb"><div class="wrap narrow"><p class="label">Our digital strategist</p><h1>{t}</h1></div></section>
<section><div class="wrap narrow prose">{b}</div></section>""", description="Lisa Romano leads digital strategy at M | Academy.")

quotes = []
for bb in blocks("testimonials"):
    if bb["t"] == "quote":
        q, _, w = bb["v"].split("#block-")[0].strip().partition("—")
        quotes.append((q.strip().strip("“”\" "), re.sub(r"\s+,", ",", w.strip())))
page("testimonials", "Testimonials", f"""
<section class="case-head" style="--c:#bac5b6"><div class="wrap narrow"><p class="label">Testimonials</p><h1>Kind words.</h1></div></section>
<section><div class="wrap narrow">{''.join(f'<figure class="quote"><blockquote>“{html.escape(q)}”</blockquote><figcaption>— {html.escape(w)}</figcaption></figure>' for q, w in quotes)}</div></section>""",
     description="What clients including Hudson, Athena and Cover Genius say about M | Academy.")

lines = []
if CONTACT_EMAIL: lines.append(f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>')
if CONTACT_PHONE: lines.append(f'<a href="tel:{CONTACT_PHONE.replace(" ", "")}">{CONTACT_PHONE}</a>')
page("contact-us", "Contact", f"""
<section class="case-head" style="--c:#89d9e7"><div class="wrap narrow"><p class="label">Contact</p><h1>Get in touch</h1></div></section>
<section><div class="wrap narrow contact-card">
<p>Based in Sydney, Australia. We’d love to hear about your brand.</p>
{'<p>' + '<br>'.join(lines) + '</p>' if lines else '<!-- Add CONTACT_EMAIL / CONTACT_PHONE in build.py -->'}
</div></section>""", description="Get in touch with M | Academy, Sydney.")

# ======================= 404, sitemap, misc =======================
page("404-tmp", "Page not found", """
<section class="case-head" style="--c:#f84ba0"><div class="wrap narrow"><p class="label">404</p><h1>This page has wandered off.</h1></div></section>
<section><div class="wrap narrow"><a class="btn" href="/">Back home</a></div></section>""")
PAGES_BUILT.remove("404-tmp")
os.replace(f"{ROOT}/404-tmp/index.html", f"{ROOT}/404.html"); os.rmdir(f"{ROOT}/404-tmp")
s = open(f"{ROOT}/404.html").read().replace('href="../', 'href="/').replace('src="../', 'src="/')
open(f"{ROOT}/404.html", "w").write(s)

open(f"{ROOT}/CNAME", "w").write(DOMAIN + "\n")
open(f"{ROOT}/assets/favicon.svg", "w").write(MARK.replace('class="mark" ', 'xmlns="http://www.w3.org/2000/svg" ')
    .replace('class="p-dark"', 'fill="#231f20"').replace('class="p-light"', 'fill="#b8b8b8"').replace(' aria-hidden="true"', ''))
open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>https://{DOMAIN}/{u + '/' if u else ''}</loc></url>\n" for u in PAGES_BUILT) + "</urlset>\n")
open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
print("built", len(PAGES_BUILT), "pages:", ", ".join(p or "home" for p in PAGES_BUILT))
