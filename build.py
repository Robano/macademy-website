"""Builds the M | Academy static site from _source/content.json (pulled from the old Squarespace site).

Run:  python3 build.py      (from this folder; no dependencies)
Edit: page text lives in _source/content.json; layout and extra copy live in this file.
"""
import os, re, json, html
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "macademy.com.au"
CONTACT_EMAIL = "rob@macademy.com.au"   # never shown on the site; only used as the form's delivery address
# The contact form posts to FormSubmit (free, no account). After the first submission FormSubmit emails an
# activation link to CONTACT_EMAIL and a random alias; paste that alias here to hide the address from the page source.
FORM_ALIAS = ""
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


MARK = """<svg class="logo" viewBox="0 0 283.5 213" role="img" aria-label="M | Academy"><g class="p-dark"><polygon points="187.7,154.6 187.7,51.5 143.6,0 143.6,103.1"/><polygon points="95.7,154.6 95.7,51.5 139.9,0 139.9,103.1"/><polygon points="92,154.6 92,51.5 47.9,0 47.9,103.1"/><polygon points="0,154.6 0,51.5 44.2,0 44.2,103.1"/></g><g class="p-light"><polygon points="283.5,154.6 283.5,51.5 239.3,0 239.3,103.1"/><polygon points="191.4,154.6 191.4,51.5 235.6,0 235.6,103.1"/></g><g class="wm"><path d="M28.3,194.5l3.2-16.6l5.3,12l5.5-12l2.9,16.6h-2.4l-1.5-9.3l-4.6,10l-4.4-10l-1.7,9.3H28.3z"/><path d="M101,190.8h-6.6l-1.7,3.7h-2.5l7.6-16.4l7.4,16.4h-2.5L101,190.8z M100,188.6l-2.3-5.2l-2.4,5.2H100z"/><path d="M128,179.9v2.8c-1.3-1.1-2.7-1.7-4.2-1.7c-1.6,0-2.9,0.6-4,1.7c-1.1,1.1-1.6,2.5-1.6,4.2c0,1.6,0.5,3,1.6,4.1 c1.1,1.1,2.4,1.7,4,1.7c0.8,0,1.5-0.1,2.1-0.4c0.3-0.1,0.7-0.3,1-0.5c0.3-0.2,0.7-0.5,1.1-0.8v2.8c-1.3,0.8-2.7,1.1-4.2,1.1 c-2.2,0-4.1-0.8-5.6-2.3c-1.6-1.6-2.3-3.4-2.3-5.6c0-2,0.7-3.7,1.9-5.3c1.6-1.9,3.7-2.8,6.2-2.8 C125.4,178.8,126.7,179.2,128,179.9z"/><path d="M150.6,190.8H144l-1.7,3.7h-2.5l7.6-16.4l7.4,16.4h-2.5L150.6,190.8z M149.7,188.6l-2.3-5.2l-2.4,5.2H149.7z"/><path d="M167,194.5v-15.4h3.2c1.6,0,2.8,0.2,3.7,0.5c1,0.3,1.8,0.8,2.6,1.5c1.6,1.5,2.4,3.4,2.4,5.7c0,2.4-0.8,4.3-2.5,5.8 c-0.8,0.7-1.7,1.2-2.6,1.5c-0.9,0.3-2.1,0.4-3.6,0.4H167z M169.3,192.4h1c1,0,1.9-0.1,2.6-0.3c0.7-0.2,1.3-0.6,1.9-1.1 c1.1-1,1.7-2.4,1.7-4.1c0-1.7-0.6-3.1-1.7-4.1c-1-0.9-2.5-1.4-4.5-1.4h-1V192.4z"/><path d="M200.6,181.3h-6.2v3.7h6v2.2h-6v5.2h6.2v2.2h-8.5v-15.4h8.5V181.3z"/><path d="M213.3,194.5l3.2-16.6l5.3,12l5.5-12l2.9,16.6h-2.4l-1.5-9.3l-4.6,10l-4.4-10l-1.7,9.3H213.3z"/><path d="M246.9,187.9l-5-8.8h2.7l3.5,6.2l3.5-6.2h2.7l-5.1,8.8v6.7h-2.3V187.9z"/><rect x="71.1" y="162.8" width="1" height="50.2"/></g></svg>"""
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -64.5 283.5 283.5"><g fill="#231f20"><polygon points="187.7,154.6 187.7,51.5 143.6,0 143.6,103.1"/><polygon points="95.7,154.6 95.7,51.5 139.9,0 139.9,103.1"/><polygon points="92,154.6 92,51.5 47.9,0 47.9,103.1"/><polygon points="0,154.6 0,51.5 44.2,0 44.2,103.1"/></g><g fill="#b3b3b3"><polygon points="283.5,154.6 283.5,51.5 239.3,0 239.3,103.1"/><polygon points="191.4,154.6 191.4,51.5 235.6,0 235.6,103.1"/></g></svg>"""

NAV = [("Why", "why-us/"), ("We", "people/"), ("Work", "work/")]
FOOTER_LINKS = [("Work", "work/"), ("Why us", "why-us/"), ("People", "people/"), ("Testimonials", "testimonials/"), ("Contact", "contact-us/")]
PAGES_BUILT = []
ARROW = '<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ARROW_NE = '<svg class="arrow ne" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg>'


def page(slug, title, body, *, active=None, tone="dark", description="", og_image="athena-brand-05a.webp"):
    """tone = colour of header text before scrolling ('light' only over dark bands)."""
    depth = slug.count("/") + (1 if slug else 0)
    r = "../" * depth
    def href(p): return (r + p) or "./"
    nav = "".join(f'<a href="{href(p)}"{" aria-current=page" if active == k else ""}>{k}</a>' for k, p in NAV)
    links = "".join(f'<li><a href="{href(p)}">{t}</a></li>' for t, p in FOOTER_LINKS)
    full_title = f"{title} — M | Academy" if title else "M | Academy — Brand consultancy, Sydney"
    desc = description or "Sydney brand consultancy creating new brands and bringing old ones back to life."
    doc = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="https://{DOMAIN}/{slug + '/' if slug else ''}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(full_title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="https://{DOMAIN}/images/orig/{og_image}">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..600&family=Plus+Jakarta+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/style.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-tone="{tone}">
  <a class="brand" href="{href('')}" aria-label="M | Academy home">{MARK}</a>
  <nav class="nav" aria-label="Main">{nav}<a class="nav-cta" href="{href('contact-us/')}"{" aria-current=page" if active == "Contact" else ""}>Start a project</a></nav>
</header>
<main id="main">
{body.replace('{R}', r)}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="footer-kicker">Got a brand to build, or one to bring back to life?</p>
    <a class="footer-cta" href="{href('contact-us/')}">Let’s talk {ARROW}</a>
    <div class="footer-row">
      <a class="footer-brand" href="{href('')}" aria-label="M | Academy home">{MARK}</a>
      <ul class="footer-links">{links}</ul>
    </div>
    <p class="legal">© M | Academy Pty Ltd · ACN 667 847 967 · Sydney, Australia</p>
  </div>
</footer>
<script>
(function(){{var h=document.querySelector('.site-header');function s(){{h.classList.toggle('scrolled',window.scrollY>24)}}s();window.addEventListener('scroll',s,{{passive:true}});
var els=document.querySelectorAll('.reveal');if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches){{els.forEach(function(e){{e.classList.add('in')}});return}}
var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target)}}}})}},{{rootMargin:'0px 0px -8% 0px'}});els.forEach(function(e){{io.observe(e)}});}})();
</script>
</body>
</html>
"""
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(doc)
    PAGES_BUILT.append(slug)


def redirect(slug, to):
    """Old address kept alive: sends visitors (and search engines, via canonical) to the new page."""
    d = os.path.join(ROOT, slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(
        f'<!DOCTYPE html><html lang="en-AU"><head><meta charset="utf-8"><title>Moved — M | Academy</title>'
        f'<link rel="canonical" href="https://{DOMAIN}/{to}"><meta name="robots" content="noindex">'
        f'<meta http-equiv="refresh" content="0; url=/{to}"></head><body><p><a href="/{to}">This page has moved.</a></p></body></html>\n')


def blocks(slug): return SRC["pages"][slug]["blocks"]


def page_head(label, title, colour=None, lead="", light=False):
    """Plain white page title used by text pages (colour/light kept for call compatibility)."""
    return (f'<section class="page-title"><div class="wrap"><p class="label">{label}</p><h1 class="mega">{title}</h1>'
            f'{f"<p class=lede>{lead}</p>" if lead else ""}</div></section>')


# ======================= CASE STUDY DATA =======================
CASES = [
    # slug, gallery, client, service, summary, colour, feature image, listed on /work
    ("athena-case-study", "athena", "Athena", "Brand launch",
     "A new identity and visual language for Australia’s newest home loan lender.",
     "#f84ba0", "athena-brand-05a.webp", True),
    ("cover-genius-case-study", "cover-genius", "Cover Genius", "Brand refresh",
     "A new brand strategy and a revamped global identity for the international insurtech.",
     "#ffe500", "cover-genius-tee-02.webp", True),
    ("codafication", "codafication-gallery", "Codafication", "Brand strategy",
     "Strategy, identity, tone of voice and go-to-market for Codafication’s new product, Crunchwork.",
     "#ffe500", "cw-brand-15.webp", True),
    ("hudson-case-study", "hudson-rebrand", "Hudson", "Brand refresh",
     "An overhaul of Hudson’s entire global brand, bringing it firmly into the 21st century.",
     "#01b0b0", "hudson-signage-04.webp", True),
    ("alpha-indigo-case-study", "alpha-indigo", "Alpha Indigo", "Brand launch",
     "A new brand structure and a distinctive identity for the artificial intelligence agency.",
     "#00c8f8", "ai-brand-05-7m0lt.webp", True),
    ("otivo-case-study", "otivo", "Otivo", "Rebrand",
     "A new strategy, name, tone of voice and visual language for Australia’s fastest-growing financial advice firm.",
     "#0064ff", "ot-packaging.webp", True),
    ("task-case-study", "task", "TASK", "Brand and website",
     "A new brand, tone of voice and website for The After School Klub.",
     "#02db00", "task-signage-01.webp", False),
    ("strip-tees-case-study", "strip-tees", "Strip Tees", "Brand launch",
     "A name, identity and an entire suite of products for the football fashion label.",
     "#ff0100", "sokkah-07.webp", False),
]
LISTED = [c for c in CASES if c[7]]


def tile(c, size, eager=False):
    """Work tile: big image first, then client + service. size = 'full' or 'half'."""
    slug, gal, client, service, text, colour, img, _ = c
    return (f'<a class="tile tile-{size} reveal" href="{{R}}{slug}/" style="--c:{colour}">'
            f'<span class="tile-media">{img_tag(img, f"{client} — {service.lower()} by M | Academy", eager=eager)}</span>'
            f'<span class="tile-cap"><span class="tile-title">{client}</span>'
            f'<span class="tile-meta"><span class="tile-service">{service}</span><span class="tile-text">{text}</span></span>'
            f'<span class="tile-go">{ARROW_NE}</span></span></a>')


def showcase(cases, eager_first=True):
    """Rhythm: full, half + half, full, half + half …"""
    out, i, row = [], 0, 0
    while i < len(cases):
        if row % 2 == 0 or i == len(cases) - 1:
            out.append(tile(cases[i], "full", eager=eager_first and i == 0)); i += 1
        else:
            out.append(tile(cases[i], "half") + tile(cases[i + 1], "half")); i += 2
        row += 1
    return f'<div class="showcase">{"".join(out)}</div>'


# ======================= HOME =======================
CLIENT_NAMES = ["Alpha Indigo", "ALDI", "Arena", "Athena", "Codafication", "Cover Genius", "CP", "Crunchwork",
                "Design for Deviants", "Royal Ace Handball League", "Fireglow", "Foxtel", "Greenr", "Hudson",
                "Lifestyle", "Napoleonic", "Orange Line", "Otivo", "Rental Cover", "Simon Says", "Sokkah Aid",
                "Strip Tees", "Sydney FC", "Talking2Morrow", "TASK", "Telstra", "Tomorrows", "UNSW", "Urban Grow",
                "XCover"]
CLIENT_FILES = ["alpha-indigo", "aldi", "arena", "athena", "codafication", "cover-genius", "cp", "crunchwork",
                "design-for-deviants", "royal-ace", "fireglow", "foxtel", "greenr", "hudson", "lifestyle", "napoleonic",
                "orange-line", "otivo", "rental-cover", "simon-says", "sokkah-aid", "strip-tees", "sydney-fc",
                "talking2morrow", "task", "telstra", "tomorrows", "unsw", "urban-grow", "xcover"]
def logo_li(i):
    from PIL import Image
    svg = os.path.join(ROOT, f"images/clients/{CLIENT_FILES[i]}.svg")
    if os.path.exists(svg):   # vector logos supplied directly (e.g. Otivo icon)
        vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', open(svg).read())
        w, h = round(float(vb.group(1))), round(float(vb.group(2)))
        return f'<li><img src="{{R}}images/clients/{CLIENT_FILES[i]}.svg" alt="{CLIENT_NAMES[i]}" width="{w}" height="{h}" loading="lazy"></li>'
    w, h = Image.open(os.path.join(ROOT, f"images/clients/{CLIENT_FILES[i]}.png")).size
    return f'<li><img src="{{R}}images/clients/{CLIENT_FILES[i]}.png" alt="{CLIENT_NAMES[i]}" width="{w}" height="{h}" loading="lazy"></li>'
logos = "".join(logo_li(i) for i in range(len(CLIENT_FILES)))

SERVICES = [
    ("Brand strategy", "Positioning, purpose, architecture and naming — the thinking everything else rests on."),
    ("Identity", "Logos, visual languages and brand guidelines that hold up in every format."),
    ("Tone of voice", "How a brand sounds, plus the copywriting to prove it."),
    ("Advertising and digital", "Campaigns, websites and digital products that launch the brand into the world."),
    ("Retail and environments", "Stores, signage, interiors and merchandise."),
    ("Publishing", "Magazines, books and brochures, from masthead to final page."),
]
services = "".join(f'<li class="reveal"><span class="svc-num">{i:02d}</span><span class="svc-name">{n}</span><span class="svc-text">{t}</span></li>'
                   for i, (n, t) in enumerate(SERVICES, 1))

PEOPLE = [
    # key, name, role, summary, previously, photo (shown only when every person has one, so billing stays equal)
    ("rob", "Rob Morrison", "Founder and creative director",
     "Rob has spent more than 25 years creating brands, campaigns and products — as creative director at RBI, 3 mobile and "
     "Cummins&amp;Partners, and leading brand governance across Vodafone Australia. He was named Australian Designer of the Year, "
     "and founded M | Academy in 2015.",
     ["RBI", "Foxtel", "3 mobile", "Vodafone", "Cummins&amp;Partners"], "headshot-05a.webp", "our-founder"),
    ("lisa", "Lisa Romano", "Digital strategist",
     "Lisa is an award-winning digital product strategist who leads all of M | Academy’s digital strategy projects. "
     "She was Head of Product Strategy and Development at News Corp Australia, helped launch ABC iview, and coaches product teams at General Assembly.",
     ["News Corp Australia", "ABC", "Foxtel", "Destination NSW", "Circle In"], None, "our-digital-strategist"),
]
SHOW_PHOTOS = all(p[5] for p in PEOPLE)

def person_media(p):
    key, name = p[0], p[1]
    if SHOW_PHOTOS:
        return f'<span class="person-media">{img_tag(p[5], name)}</span>'
    initials = "".join(w[0] for w in name.split()[:2])
    return f'<span class="person-media monogram" aria-hidden="true"><span>{initials}</span></span>'

people_teaser = "".join(
    f'<a class="person-teaser reveal" href="{{R}}people/#{p[0]}">{person_media(p)}'
    f'<span class="pt-name">{p[1]}</span><span class="pt-role">{p[2]}</span></a>' for p in PEOPLE)

home = f"""
<section class="home-hero">
  <div class="wrap">
    <h1 class="mega hero-line">We create new brands <em>and bring old ones back to life.</em></h1>
    <div class="hero-foot">
      <p>M | Academy is a brand consultancy in Sydney. We unlock the essence of a brand, then translate it into how a business looks and sounds.</p>
      <a class="btn" href="{{R}}work/">See the work {ARROW}</a>
    </div>
  </div>
</section>

<section class="work-section">
  <div class="wrap">{showcase(LISTED)}
    <p class="more-work"><a class="text-link" href="{{R}}work/">All projects {ARROW}</a></p>
  </div>
</section>

<section class="section services-section">
  <div class="wrap two-col">
    <div class="col-head"><p class="label">What we do</p>
      <h2 class="display">We get to the heart of <em>who</em> a brand is, <em>what</em> it does and <em>why</em> it does it.</h2>
      <p class="col-note">Drawing on more than 25 years in advertising, television, retail, merchandise, publishing and new technology.</p></div>
    <ol class="services">{services}</ol>
  </div>
</section>

<section class="section quote-section">
  <div class="wrap">
    <figure class="quote mega-quote reveal"><blockquote>“Rob’s understanding of branding, and his ability to extract our DNA, vision and purpose from multiple stakeholders, was first class.”</blockquote>
    <figcaption><strong>Luke Targett</strong> Head of Marketing, Cover Genius</figcaption></figure>
    <a class="text-link" href="{{R}}testimonials/">More from our clients {ARROW}</a>
  </div>
</section>

<section class="section people-section">
  <div class="wrap two-col">
    <div class="col-head"><p class="label">People</p><h2 class="display">Small by design. Senior on every project.</h2>
      <a class="text-link" href="{{R}}people/">Meet the team {ARROW}</a></div>
    <div class="people-teasers">{people_teaser}</div>
  </div>
</section>

<section class="section clients-section">
  <div class="wrap">
    <p class="label">Selected clients</p>
    <ul class="logo-wall">{logos}</ul>
  </div>
</section>"""
page("", "", home, active=None, tone="dark")


# ======================= FACT-CHECK CORRECTIONS (Dec 2026) =======================
# Each (slug, old, new) is applied to the case-study copy; build fails if the old text is missing.
CORRECTIONS = [
    ("cover-genius-case-study", "(in just 4 weeks with eBay, Cover Genius enjoyed a 513% growth in warranty revenue). In October 2021, Cover Genius secured partnerships with Amazon (the largest retailer in the world) and Ryanair.",
     "(within four weeks, eBay saw 513% growth in add-on protection sales). In late 2021, Cover Genius secured partnerships with Amazon (the largest retailer in the world) and Ryanair."),
    ("cover-genius-case-study", "By February 2022, Cover Genius had sold a staggering 10m policies and was valued at $1b.",
     "In September 2021, Cover Genius was valued at A$1 billion, and by February 2022 it had sold more than 10 million policies."),
    ("cover-genius-case-study", "2020: Awarded #1 fastest growing company by the Financial Times.",
     "2020: Ranked #1 in the Financial Times’ list of the fastest-growing companies in Asia-Pacific."),
    ("cover-genius-case-study", "2022: Added retail giant Amazon as a partner as well as Ryanair.",
     "2021: Added retail giant Amazon and Ryanair as partners."),
    ("athena-case-study", "$345 million in applications in just under a week after the launch.",
     "$345 million in applications within a week of launch."),
    ("athena-case-study", "Later that year they raised $70 million — the largest ever Australian-led venture capital round.",
     "Later that year they raised $70 million — at the time, the largest ever Australian-led venture capital round."),
    ("codafication", "confidentially clauses", "confidentiality clauses"),
    ("codafication", "WHO Codification were", "WHO Codafication were"),
    ("task-case-study", "are one of the fastest-growing providers of child care services for Australian school kids.",
     "is a fast-growing provider of before and after school care for kids across New South Wales."),
    ("athena-case-study", "and adverting examples", "and advertising examples"),
]

# Impact stats shown under each case-study header. (value, label); sources listed beneath.
STATS = {
    "athena-case-study": ([("$345m", "in loan applications within a week of launch"), ("$90m", "Series D in 2021 — a record for a locally led round"),
                           ("$6.8bn+", "in home loans settled by late 2025"), ("~20%", "stake acquired by REA Group in 2024")],
                          [("CMO", "https://www.cmo.com.au/article/print/658406/athena-we-re-into-mortgage-bondage/"),
                           ("Broker Daily", "https://brokerdaily.au/lender/15636-athena-announces-90m-funding-round"),
                           ("Your Mortgage", "https://www.yourmortgage.com.au/home-loan-lenders/athena"),
                           ("Savings.com.au", "https://www.savings.com.au/home-loans/lenders/athena-home-loans")]),
    "cover-genius-case-study": ([("US$1.9bn", "valuation after a US$100m raise in 2026"), ("240m", "policies delivered through partner platforms"),
                                 ("+50%", "revenue growth in 2025"), ("#1", "fastest-growing company in Asia-Pacific (FT, 2020)")],
                                [("Vista Equity Partners", "https://www.vistaequitypartners.com/?p=21933"),
                                 ("Capital Law", "https://www.capitallaw.co.uk/news/congratulations-to-cover-genius/")]),
    "codafication": ([("IAG", "selected Crunchwork for its property claims supply chain"), ("Suncorp", "chose Crunchwork for property claims"),
                      ("2024", "winner, Guidewire Insurtech Vanguards Pitch Day")],
                     [("CFOtech", "https://cfotech.com.au/story/iag-taps-codafication-s-crunchwork-to-streamline-claims"),
                      ("insuranceNEWS", "https://www.insurancenews.com.au/insurtech/suncorp-chooses-crunchwork-for-property-claims"),
                      ("insuranceNEWS", "https://www.insurancenews.com.au/insurtech/codafication-heads-abroad-as-claims-tech-in-vogue")]),
    "otivo-case-study": ([("833%", "increase in users after the rebrand"), ("400%+", "increase in revenue"),
                          ("89%", "of users act on the advice they receive"), ("6", "industry awards won in 2026")], []),
    "hudson-case-study": ([("23", "countries the new brand launched in"), ("8", "months from brief to global launch")], []),
    "task-case-study": ([("2013", "founded by two local parents"), ("Dozens", "of school sites across NSW")],
                        [("Wycliffe Christian School", "https://wycliffe.nsw.edu.au/?p=1700")]),
}


FIXED = set()

def stats_strip(slug):
    if slug not in STATS: return ""
    items, srcs = STATS[slug]
    cells = "".join(f'<div class="stat reveal"><span class="stat-value">{v}</span><span class="stat-label">{l}</span></div>' for v, l in items)
    src = (' · '.join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in srcs))
    src_html = f'<p class="stat-sources">Sources: {src}</p>' if src else ""
    return f'<section class="impact"><div class="wrap"><p class="label">Impact</p><div class="stats">{cells}</div>{src_html}</div></section>'


def gallery_html(gallery, client, skip):
    """Image-led gallery: wide shots run full width, the rest pair up two by two."""
    items = []
    for it in SRC["galleries"][gallery]:
        name = img_name(it["assetUrl"])
        if not name or name == skip: continue
        t = (it.get("title") or "").strip(); cap = clean(it.get("body") or it.get("excerpt") or "")
        alt = strip_tags(cap)[:140] or t or client
        w, h = DIMS.get(name, [1, 1])
        fc = (f'<figcaption>{f"<span class=fig-title>{html.escape(t.capitalize() if t.isupper() else t)}</span>" if t else ""}{cap}</figcaption>' if (t or cap) else "")
        items.append(["full" if w / h >= 1.45 else "half", f'{img_tag(name, alt)}{fc}'])
    # an odd half left on its own becomes full width so rows never end with a gap
    i = 0
    while i < len(items):
        if items[i][0] == "half":
            j = i
            while j < len(items) and items[j][0] == "half": j += 1
            if (j - i) % 2: items[j - 1][0] = "full"
            i = j
        else: i += 1
    return "".join(f'<figure class="g-{k} reveal">{v}</figure>' for k, v in items)


# ======================= CASE STUDIES =======================
def case_body(i):
    slug, gallery, client, service, text, colour, feature, listed = CASES[i]
    bl = blocks(slug)
    intro, sections, quotes = "", [], []
    for b in bl:
        if b["t"] == "html":
            h = clean(b["v"])
            m = re.match(r"^<h1>(.*?)</h1>(.*)$", h, re.S)
            if m and not intro:
                intro = re.sub(r"</?(strong|b|em|i)>", "", m.group(1)); h = m.group(2).strip()
            if h: sections.append(h)
        elif b["t"] == "quote":
            q = b["v"].split("#block-")[0].strip()
            parts = re.split(r"\n\s*—\s*", q, maxsplit=1)
            quotes.append((parts[0].strip().strip("“”\" "), parts[1].strip().lstrip("​") if len(parts) > 1 else ""))
    body = "\n".join(sections)
    for sl, old, new in CORRECTIONS:
        if sl != slug: continue
        if old in intro: intro = intro.replace(old, new); FIXED.add((sl, old))
        if old in body: body = body.replace(old, new); FIXED.add((sl, old))
    body = re.sub(r"<h3>(.*?)</h3>", lambda m: f'<h2>{re.sub("</?(strong|b|em|i)>", "", m.group(1)).strip().capitalize()}</h2>', body, flags=re.S)
    # story rows: section label on the left, copy on the right
    parts = re.split(r"(<h2>.*?</h2>)", body, flags=re.S)
    rows = [f'<div class="story-row"><div></div><div class="prose">{parts[0]}</div></div>'] if parts[0].strip() else []
    for k in range(1, len(parts), 2):
        label = re.sub(r"</?h2>", "", parts[k])
        rows.append(f'<div class="story-row reveal"><h2 class="story-label">{label}</h2><div class="prose">{parts[k + 1]}</div></div>')
    qhtml = "".join(f'<figure class="quote mega-quote reveal"><blockquote>“{html.escape(q)}”</blockquote>'
                    f'{f"<figcaption>{html.escape(w)}</figcaption>" if w else ""}</figure>' for q, w in quotes)
    order = [c for c in CASES if c[7]]
    nxt = order[(order.index(CASES[i]) + 1) % len(order)] if listed else order[0]
    grid = " g-squares" if gallery == "strip-tees" else ""
    return f"""
<section class="case-head">
  <div class="wrap">
    <p class="label"><span class="dot" style="--c:{colour}"></span>{service}</p>
    <h1 class="mega">{client}</h1>
    <p class="lede">{intro}</p>
  </div>
</section>
<section class="case-hero" style="--c:{colour}"><div class="wrap"><div class="case-hero-media">{img_tag(feature, f"{client} brand identity by M | Academy", eager=True)}</div></div></section>
{stats_strip(slug)}
<section class="section story"><div class="wrap">{''.join(rows)}</div></section>
{f'<section class="section case-quotes"><div class="wrap">{qhtml}</div></section>' if qhtml else ''}
<section class="gallery{grid}"><div class="wrap">{gallery_html(gallery, client, feature)}</div></section>
<a class="next-project" href="{{R}}{nxt[0]}/">
  <span class="wrap next-inner"><span class="label">Next project</span><span class="next-title">{nxt[2]} {ARROW}</span>
  <span class="next-media">{img_tag(nxt[6], "")}</span></span>
</a>"""


for i, c in enumerate(CASES):
    slug = c[0]
    intro_text = strip_tags(clean(next(b["v"] for b in blocks(slug) if b["t"] == "html")))
    page(slug, f"{c[2]} {c[3].lower()}", case_body(i), active="Work", tone="dark",
         description=intro_text[:155], og_image=c[6])

missing = [(a, b[:50]) for a, b, _ in CORRECTIONS if (a, b) not in FIXED]
assert not missing, f"Corrections not applied: {missing}"

# ======================= WORK =======================
work = f"""
{page_head("Work", "Brands we’ve built, <em>and brands we’ve brought back.</em>")}
<section class="work-section"><div class="wrap">{showcase(LISTED)}</div></section>"""
page("work", "Work", work, active="Work",
     description="Recent brand launches and refreshes by M | Academy: Athena, Cover Genius, Codafication, Hudson, Alpha Indigo and Otivo.",
     og_image="cover-genius-tee-02.webp")

# ======================= SIMPLE PAGES =======================
def simple(slug):
    title, parts = "", []
    for b in blocks(slug):
        if b["t"] == "html":
            h = clean(b["v"])
            m = re.match(r"^<h1>(.*?)</h1>(.*)$", h, re.S)
            if m and not title: title = re.sub(r"</?(strong|b)>", "", m.group(1)); h = m.group(2).strip()
            if h: parts.append(h)
    body = "\n".join(parts)
    body = re.sub(r"<h2>(.*?)</h2>", r'<p class="lead">\1</p>', body, flags=re.S)
    return title, body

SOFT = None
t, b = simple("why-us")
b = re.sub(r"<strong>FOCUS</strong>\s*", "", b)
items = re.findall(r"<p>(means .*?)</p>", b, re.S)
rest = re.sub(r"<p>means .*?</p>", "", b, flags=re.S)
focus = "".join(f'<li class="reveal"><span class="svc-num">{n:02d}</span><span class="svc-name">Focus</span><span class="svc-text">{txt}</span></li>' for n, txt in enumerate(items, 1))
page("why-us", "Why choose us", f"""
{page_head("Why us", "Going small <em>can provide big results.</em>")}
<section class="section"><div class="wrap two-col">
  <div class="col-head"><div class="prose">{rest}</div></div>
  <ol class="services">{focus}</ol>
</div></section>""", active="Why", description="Why a boutique brand consultancy delivers big results: focus.")

# ----- People: Rob and Lisa, equal billing -----
person_bios = {}
for p in PEOPLE:
    _, bio = simple(p[6])
    if p[0] == "lisa": bio = bio.replace("where she up the digital", "where she set up the digital")
    person_bios[p[0]] = bio
people_html = "".join(f"""
<article class="person reveal" id="{p[0]}">
  {person_media(p)}
  <h2 class="person-name">{p[1]}</h2>
  <p class="person-role">{p[2]}</p>
  <p class="person-summary">{p[3]}</p>
  <p class="person-prev"><span>Previously</span> {' · '.join(p[4])}</p>
  <details class="person-bio"><summary>Read {p[1].split()[0]}’s full bio</summary><div class="prose">{person_bios[p[0]]}</div></details>
</article>""" for p in PEOPLE)
page("people", "People", f"""
{page_head("People", "The people <em>behind the brands.</em>", lead="A small, senior team. The people you brief are the people who do the work.")}
<section class="section people-page"><div class="wrap people-grid">{people_html}</div></section>""",
     active="We", description="Meet Rob Morrison and Lisa Romano, the people behind M | Academy.", og_image="athena-brand-05a.webp")
for p in PEOPLE: redirect(p[6], "people/")

quotes = []
for bb in blocks("testimonials"):
    if bb["t"] == "quote":
        q, _, w = bb["v"].split("#block-")[0].strip().partition("—")
        quotes.append((q.strip().strip("“”\" "), re.sub(r"\s+,", ",", w.strip())))
page("testimonials", "Testimonials", f"""
{page_head("Testimonials", "Kind words <em>from our clients.</em>")}
<section class="section"><div class="wrap testimonial-list">{''.join(f'<figure class="quote reveal"><blockquote>“{html.escape(q)}”</blockquote><figcaption>{html.escape(w)}</figcaption></figure>' for q, w in quotes)}</div></section>""",
     description="What clients including Hudson, Athena and Cover Genius say about M | Academy.")

FORM_ACTION = f"https://formsubmit.co/{FORM_ALIAS or CONTACT_EMAIL}"
PROJECT_TYPES = ["A new brand", "A brand refresh", "Brand strategy", "Something else"]
contact_form = f"""
<form class="enquiry" action="{FORM_ACTION}" method="POST">
  <input type="hidden" name="_subject" value="New enquiry from macademy.com.au">
  <input type="hidden" name="_template" value="table">
  <input type="hidden" name="_next" value="https://{DOMAIN}/contact-us/thanks/">
  <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="field-row">
    <div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
    <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
  </div>
  <div class="field"><label for="f-company">Company <span class="opt">(optional)</span></label><input id="f-company" name="company" type="text" autocomplete="organization"></div>
  <fieldset class="field">
    <legend>What can we help with?</legend>
    <div class="choice-row">{''.join(f'<label class="choice"><input type="radio" name="project" value="{t}"{" required" if i == 0 else ""}><span>{t}</span></label>' for i, t in enumerate(PROJECT_TYPES))}</div>
  </fieldset>
  <div class="field"><label for="f-msg">Tell us about your brand</label><textarea id="f-msg" name="message" rows="6" required placeholder="What you do, what you need, and any timing we should know about."></textarea></div>
  <button class="btn" type="submit">Send message {ARROW}</button>
  <p class="form-note">We’ll reply within a couple of business days. Your details are only used to respond to your enquiry.</p>
</form>"""
page("contact-us", "Contact", f"""
{page_head("Contact", "Let’s talk <em>about your brand.</em>", SOFT, "Whether you’re launching something new or breathing life into something old, we’d love to hear about it.")}
<section class="section contact-section"><div class="wrap two-col">
  <div class="col-head"><p class="col-note">Tell us a little about your brand and what you’re hoping to achieve. Rob or Lisa will get back to you within a couple of business days.</p></div>
  {contact_form}</div></section>""", active="Contact",
     description="Tell M | Academy about your brand. A Sydney brand consultancy creating new brands and resuscitating old ones.")

page("contact-us/thanks", "Thanks", f"""
{page_head("Message sent", "Thanks — we’ve got your message", SOFT, "We’ll be in touch within a couple of business days. In the meantime, have a look through some recent work.")}
<section class="section"><div class="wrap"><a class="btn" href="{{R}}work/">See our work {ARROW}</a> <a class="btn btn-ghost" href="{{R}}">Back to home</a></div></section>""",
     description="Thanks for getting in touch with M | Academy.")
PAGES_BUILT.remove("contact-us/thanks")

# ======================= 404, sitemap, misc =======================
page("404-tmp", "Page not found", f"""
{page_head("404", "This page has wandered off", SOFT, "The link may be old, or the page may have moved.")}
<section class="section"><div class="wrap"><a class="btn" href="/">Back to home {ARROW}</a> <a class="btn btn-ghost" href="/work/">See our work</a></div></section>""")
PAGES_BUILT.remove("404-tmp")
os.replace(f"{ROOT}/404-tmp/index.html", f"{ROOT}/404.html"); os.rmdir(f"{ROOT}/404-tmp")
s = open(f"{ROOT}/404.html").read().replace('href="../', 'href="/').replace('src="../', 'src="/')
open(f"{ROOT}/404.html", "w").write(s)

open(f"{ROOT}/CNAME", "w").write(DOMAIN + "\n")
open(f"{ROOT}/assets/favicon.svg", "w").write(FAVICON)
open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>https://{DOMAIN}/{u + '/' if u else ''}</loc></url>\n" for u in PAGES_BUILT) + "</urlset>\n")
open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
print("built", len(PAGES_BUILT), "pages:", ", ".join(p or "home" for p in PAGES_BUILT))
