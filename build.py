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
CF_BEACON_TOKEN = "54d96b07a7fc4b79b64b7111ef56718f"   # Cloudflare Web Analytics site token (cookie-free); empty = no analytics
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


def img_tag(url_or_name, alt="", cls="", eager=False, r="{R}", sizes="(max-width: 760px) 100vw, 1400px"):
    name = url_or_name if url_or_name.endswith(".webp") and "/" not in url_or_name else img_name(url_or_name)
    if not name:
        return ""
    w, h = DIMS.get(name, [0, 0])
    s = min(1, 2000 / max(w, h)) if w else 1
    wh = f' width="{round(w * s)}" height="{round(h * s)}"' if w else ""
    c = f' class="{cls}"' if cls else ""
    lazy = "" if eager else ' loading="lazy" decoding="async"'
    # Smaller copies for phones (images/w800, images/w1200), resized from images/orig
    src_set = [f"{r}images/w{v}/{name} {v}w" for v in (800, 1200) if os.path.exists(os.path.join(ROOT, f"images/w{v}", name))]
    srcset = f' srcset="{", ".join(src_set + [f"{r}images/orig/{name} {w}w"])}" sizes="{sizes}"' if src_set and w else ""
    return f'<img src="{r}images/orig/{name}"{srcset} alt="{html.escape(alt, quote=True)}"{wh}{c}{lazy}>'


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

NAV = [("Why", "why-us/"), ("We", "about/"), ("Work", "work/")]
FOOTER_COLS = [
    ("Explore", [("Our work", "work/"), ("Why choose us", "why-us/"), ("Testimonials", "why-us/#testimonials")]),
    ("About", [("Our studio", "about/"), ("Rob Morrison", "about/#rob"), ("Lisa Romano", "about/#lisa")]),
    ("Contact", [("Start a project", "contact-us/")]),
]
PAGES_BUILT = []
DEMO_JS = """
(function(){var f=document.querySelector('.app-demo');if(!f)return;var im=f.querySelectorAll('.app-screen img'),li=f.querySelectorAll('.demo-steps li'),
tap=f.querySelector('.demo-tap'),amt=f.querySelector('.demo-amt'),toast=f.querySelector('.demo-toast'),k=0,t=null,D=3400;
if(window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
function show(n){var p=k;k=n;im.forEach(function(e,i){e.classList.toggle('on',i===k);e.classList.toggle('prev',i===p&&p!==k)});
var ch=+im[k].dataset.ch;li.forEach(function(e,i){e.classList.toggle('on',i===ch);e.classList.toggle('done',i<ch)});
f.classList.toggle('buying',/13@/.test(im[k].src));f.classList.toggle('bought',k===im.length-1);
tap.classList.remove('go');var d=im[k].dataset.tap;if(d){var xy=d.split(',');tap.style.left=xy[0]+'%';tap.style.top=xy[1]+'%';
setTimeout(function(){void tap.offsetWidth;tap.classList.add('go')},D*.55)}}
function step(){show((k+1)%im.length)}
new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!t){show(k);t=setInterval(step,D)}else if(!e.isIntersecting&&t){clearInterval(t);t=null}})},{threshold:.25}).observe(f);})();"""
SCREEN_JS = """
(function(){var v=document.querySelectorAll('.screen-view,.app-stage,.ls-anim');if(!v.length||!('IntersectionObserver' in window))return;
var o=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('playing',e.isIntersecting)})},{threshold:.25});
v.forEach(function(e){o.observe(e)});})();"""
ANALYTICS = ("\n<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
             f"data-cf-beacon='{{\"token\": \"{CF_BEACON_TOKEN}\"}}'></script>") if CF_BEACON_TOKEN else ""
ARROW = '<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


OG_JOBS = []   # (og file stem, source image, eyebrow, title) -> rendered to images/og/*.jpg by make_og.py


def page(slug, title, body, *, active=None, tone="dark", description="", og=None):
    """tone = colour of header text before scrolling: 'light' over photos/dark bands, 'dark' over light bands."""
    depth = slug.count("/") + (1 if slug else 0)
    r = "../" * depth
    def href(p): return (r + p) or "./"
    nav = "".join(f'<a href="{href(p)}"{" aria-current=page" if active == k else ""}>{k}</a>' for k, p in NAV)
    cols = "".join(f'<div><h2>{h}</h2><ul>' + "".join(f'<li><a href="{href(p)}">{t}</a></li>' for t, p in links) + "</ul></div>"
                   for h, links in FOOTER_COLS)
    full_title = f"{title} — M | Academy" if title else "M | Academy — Words. Pictures. Brands."
    desc = description or "Sydney brand consultancy creating new brands and resuscitating old ones."
    og_stem = (og.get("stem") or slug.replace("/", "-") or "home") if og else "home"
    if og: OG_JOBS.append((og_stem, og["img"], og.get("eyebrow", ""), og.get("title", "")))
    mail = f'<a class="btn btn-light" href="{href('contact-us/')}">Start a project {ARROW}</a>'
    doc = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="theme-color" content="#111111">
<link rel="canonical" href="https://{DOMAIN}/{slug + '/' if slug else ''}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="M | Academy">
<meta property="og:locale" content="en_AU">
<meta property="og:url" content="https://{DOMAIN}/{slug + '/' if slug else ''}">
<meta property="og:title" content="{html.escape(full_title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="https://{DOMAIN}/images/og/{og_stem}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(full_title, quote=True)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}assets/fonts/jakarta.woff2" as="font" type="font/woff2" crossorigin>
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
    <div class="footer-cta">
      <p class="eyebrow">Let’s talk</p>
      <p class="footer-title">What’s next <em>for your brand?</em></p>
      {mail}
    </div>
    <div class="footer-grid">
      <a class="footer-brand" href="{href('')}" aria-label="M | Academy home">{MARK}</a>
      {cols}
    </div>
    <p class="legal">© M | Academy Pty Ltd · ACN 667 847 967 · Sydney, Australia · <a href="{href('privacy/')}">Privacy</a></p>
  </div>
</footer>{ANALYTICS}
<script>
(function(){{var h=document.querySelector('.site-header');function s(){{h.classList.toggle('scrolled',window.scrollY>24)}}s();window.addEventListener('scroll',s,{{passive:true}});
var els=document.querySelectorAll('.card,.gallery figure,.stat,.focus-list li,.person,.quote,.section-head,.split>*,.spec-list,.logo-grid,.testimonial-grid .quote');
if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
els.forEach(function(e){{var r=e.getBoundingClientRect();if(r.top>innerHeight)e.classList.add('reveal')}});
var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target)}}}})}},{{rootMargin:'0px 0px -6% 0px'}});
els.forEach(function(e){{if(e.classList.contains('reveal'))io.observe(e)}});}})();{SCREEN_JS if 'screen-view' in body or 'app-stage' in body or 'ls-anim' in body else ''}{DEMO_JS if 'app-demo' in body else ''}
</script>
</body>
</html>
"""
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(doc)
    PAGES_BUILT.append(slug)


def blocks(slug): return SRC["pages"][slug]["blocks"]


def page_head(eyebrow, title, colour, lead="", light=False):
    return (f'<section class="page-head{" on-dark" if light else ""}" style="--c:{colour}"><div class="wrap">'
            f'<p class="eyebrow">{eyebrow}</p><h1>{title}</h1>{f"<p class=page-lead>{lead}</p>" if lead else ""}</div></section>')


# ======================= CASE STUDY DATA =======================
CASES = [
    ("dcx-case-study", "dcx", "dcx", "Brand launch",
     "A new brand, website and institutional platform for a crypto exchange made for everyday Australian families. <span class=card-note>Launching soon</span>",
     "#ffdb00", "dcx-magazine-03.webp", True),
    ("applied-ev-case-study", "applied-ev", "Applied EV", "Brand strategy, naming and website",
     "Brand strategy, naming and a new website for the Australian technology company helping shape the future of autonomous vehicles.",
     "#111111", "aev-warehouse.webp", True),
    # slug, gallery, client, service, card text, colour, card image, listed on /work
    ("athena-case-study", "athena", "Athena", "Brand launch",
     "A new brand identity and visual language for an Australian home loan lender challenging the big banks.",
     "#f84ba0", "athena-bus-wrap-04-card.webp", True),
    ("cover-genius-case-study", "cover-genius", "Cover Genius", "Brand refresh",
     "A new brand strategy and refreshed global identity for a leading international insurance technology company.",
     "#ffff00", "cover-genius-nyse.webp", True),
    ("codafication", "codafication-gallery", "Codafication", "Brand launch",
     "Brand strategy, identity, tone of voice and launch strategy for Codafication’s new product, Crunchwork.",
     "#ffff00", "cw-brand-15.webp", True),
    ("hudson-case-study", "hudson-rebrand", "Hudson", "Brand refresh",
     "A complete refresh of Hudson’s global brand, giving an established recruitment business a new direction.",
     "#01b0b0", "1567420285858-SDUAFHTY9X25OMYZEY7K/Hudson_Logo_02.png", True),
    ("alpha-indigo-case-study", "alpha-indigo", "Alpha Indigo", "Brand launch",
     "A new brand structure and distinctive visual identity for an artificial intelligence agency.",
     "#00c8f8", "1567717485749-7M0LTFQ1T1DDIUWILAL8/AI_brand_05.png", True),
    ("otivo-case-study", "otivo", "Otivo", "Rebrand",
     "A new name, brand strategy, tone of voice and visual identity for an Australian financial advice company making advice more accessible.",
     "#0064ff", "otivo-app-onboarding.webp", True),
    ("task-case-study", "task", "TASK", "Brand and website",
     "A new brand, tone of voice and website for The After School Klub.",
     "#02db00", "task-signage-01.webp", True),
    ("strip-tees-case-study", "strip-tees", "Strip Tees", "Brand launch",
     "A name, identity and an entire suite of products for the football fashion label.",
     "#ff0100", "1568179429132-0U6I2MPUHOB7709MUDJM/Bresciano_Still_Standing_09.jpg", False),
]
DARK = {"#0064ff", "#111111"}   # bands that need white text (Strip Tees red reads better with dark text for contrast)
LISTED = [c for c in CASES if c[7]]


def card_img(img, client):
    """Card image: a local .webp name or an original Squarespace path. Never silently empty."""
    tag = img_tag(img if img.endswith(".webp") and "/" not in img else CDN + img, f"{client} by M | Academy",
                  sizes="(max-width: 760px) 100vw, 50vw")
    assert tag, f"No card image found for {client}: {img}"
    return tag


def card(c, size=""):
    slug, gal, client, service, text, colour, img, _ = c
    return (f'<a class="card {size}" href="{{R}}{slug}/" style="--c:{colour}">'
            f'<span class="card-media">{card_img(img, client)}</span>'
            f'<span class="card-body"><span class="card-meta">{service}</span>'
            f'<span class="card-title">{client}</span><span class="card-text">{text}</span>'
            f'<span class="card-go" aria-hidden="true">{ARROW}</span></span></a>')


# ======================= HOME =======================
CLIENT_NAMES = ["AEV", "Alpha Indigo", "ALDI", "Arena", "Athena", "Codafication", "Connecta", "Cover Genius", "CP", "Crunchwork", "dcx",
                "Design for Deviants", "Royal Ace Handball League", "Fireglow", "Foxtel", "Greenr", "Hudson",
                "Lifestyle", "Napoleonic", "Orange Line", "Otivo", "Rental Cover", "Simon Says", "Sokkah Aid",
                "Strip Tees", "Sydney FC", "Talking2Morrow", "TASK", "Telstra", "Tomorrows", "UNSW", "Urban Grow",
                "XCover"]
CLIENT_FILES = ["aev", "alpha-indigo", "aldi", "arena", "athena", "codafication", "connecta", "cover-genius", "cp", "crunchwork", "dcx",
                "design-for-deviants", "royal-ace", "fireglow", "foxtel", "greenr", "hudson", "lifestyle", "napoleonic",
                "orange-line", "otivo", "rental-cover", "simon-says", "sokkah-aid", "strip-tees", "sydney-fc",
                "talking2morrow", "task", "telstra", "tomorrows", "unsw", "urban-grow", "xcover"]
def logo_li(i):
    """Equal visual weight: every logo gets roughly the same area, so wide wordmarks
    become shorter and square marks taller (width = 1em x aspect^0.4)."""
    from PIL import Image
    f = CLIENT_FILES[i]
    svg = os.path.join(ROOT, f"images/clients/{f}.svg")
    if os.path.exists(svg):
        vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', open(svg).read())
        w, h = float(vb.group(1)), float(vb.group(2)); src = f"{f}.svg"
    else:
        w, h = Image.open(os.path.join(ROOT, f"images/clients/{f}.png")).size; src = f"{f}.png"
    em = round((w / h) ** 0.4, 3)
    return (f'<li><img src="{{R}}images/clients/{src}" alt="{CLIENT_NAMES[i]}" width="{round(w)}" height="{round(h)}" '
            f'style="--w:{em}em" loading="lazy"></li>')
logos = "".join(logo_li(i) for i in range(len(CLIENT_FILES)))
SPECIALTIES = ["Brand strategy", "Brand identity + logo design", "Tone of voice", "Copywriting", "Advertising",
               "Digital", "Design", "Magazine + book design", "Retail design", "Interiors", "Merchandise"]

home = f"""
<section class="hero hero-home">
  <div class="hero-inner wrap">
    <p class="eyebrow">Words. Pictures. Brands.</p>
    <h1>Based in Sydney, we specialise in creating new brands — <em>and resuscitating old ones.</em></h1>
    <div class="hero-actions"><a class="btn btn-light" href="{{R}}work/">See our work {ARROW}</a><a class="btn btn-ghost-light" href="{{R}}contact-us/">Start a project</a></div>
  </div>
</section>

<section class="section intro">
  <div class="wrap split">
    <div><p class="eyebrow">What we do</p><h2 class="display">We unlock the essence of a brand — then translate it into how a business <em>looks</em> and <em>sounds</em>.</h2></div>
    <div class="intro-body">
      <p>We do this by being experts at understanding and creating visual languages, drawing on more than 25 years in advertising, television, retail, merchandise, publishing and new technology.</p>
      <p>Along the way we’ve won several major awards, including Australian Designer of the Year. But our true measure of success is positively transforming our clients’ brands by getting to the heart of <strong>who</strong> they are, <strong>what</strong> they do, and <strong>why</strong> they do it.</p>
      <ol class="spec-list" aria-label="Our specialties">{''.join(f'<li><span>{i:02d}</span>{s}</li>' for i, s in enumerate(SPECIALTIES, 1))}</ol>
    </div>
  </div>
</section>

<section class="section section-tight">
  <div class="wrap">
    <div class="section-head"><div><p class="eyebrow">Selected work</p><h2 class="display">Recent <em>projects</em></h2></div><a class="text-link" href="{{R}}work/">All work {ARROW}</a></div>
    <div class="card-grid">{''.join(card(c) for c in LISTED[:4])}</div>
  </div>
</section>

<section class="section quote-band">
  <div class="wrap narrow">
    <figure class="quote big"><blockquote>“Rob’s understanding of branding, and his ability to extract our DNA, vision and purpose from multiple stakeholders, was first class.”</blockquote>
    <figcaption>Luke Targett, Head of Marketing, Cover Genius</figcaption></figure>
    <a class="text-link" href="{{R}}why-us/#testimonials">Read more testimonials {ARROW}</a>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><p class="eyebrow">Selected clients</p></div></div>
    <ul class="logo-grid">{logos}</ul>
  </div>
</section>"""
page("", "", home, active=None, tone="light",
     og={"img": "athena-hero-01.webp", "eyebrow": "Words. Pictures. Brands.", "title": "Creating new brands — <em>and resuscitating old ones.</em>"})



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
    ("dcx-case-study", "an Australian cryptocurrency exchange built to feel as trusted as a big bank.",
     "a crypto exchange made for everyday Australian families, with the safety and familiarity of the bank they already use."),
]

# Impact stats shown under each case-study header. (value, label); sources listed beneath.
OG_IMG = {"dcx-case-study": "dcx-purpose.webp"}   # share image when the hero isn't a photo


def app_stage(steps, wall, alt, chapters):
    """Animated hero: a guided demo of the app. A phone walks through a real user journey, with taps,
    while the chapter list beside it tracks progress, over a slowly drifting wall of screens."""
    cols = [wall[i::6] for i in range(6)]
    col_html = "".join(
        f'<div class="wall-col">{"".join(f"<img src={chr(34)}{{R}}images/app/{n}.webp{chr(34)} alt={chr(34)}{chr(34)} width=375 height=800 loading=eager decoding=async>" for n in c + c)}</div>'
        for c in cols)
    phone = "".join(
        f'<img src="{{R}}images/app/{st[0]}@2x.webp" alt="" width="375" height="800" data-ch="{st[3]}"'
        f'{f" data-tap={chr(34)}{st[1]},{st[2]}{chr(34)}" if st[1] is not None else ""}{" class=on" if k == 0 else ""}{" fetchpriority=high" if k == 0 else ""}>'
        for k, st in enumerate(steps))
    chs = "".join(f'<li{" class=on" if k == 0 else ""}><b>{t}</b><span>{d}</span></li>' for k, (t, d) in enumerate(chapters))
    return (f'\n<section class="case-hero"><div class="wrap"><figure class="app-stage app-demo" role="img" aria-label="{alt}">'
            f'<div class="app-wall" aria-hidden="true">{col_html}</div>'
            f'<div class="demo-steps" aria-hidden="true"><p class="demo-kicker">How the app works</p><ol>{chs}</ol></div>'
            f'<div class="app-phone" aria-hidden="true"><div class="app-screen">{phone}'
            f'<span class="demo-amt">A$250</span><span class="demo-tap"></span>'
            f'<span class="demo-toast"><i>✓</i>You bought A$250 of bitcoin</span></div></div></figure></div></section>')


APP_HERO = {
    # (screen, tap x %, tap y %, chapter) — taps land on the real buttons in each screen
    "dcx-case-study": app_stage(
        [("dcx-app-00", 50, 92, 0), ("dcx-app-05", 50, 80, 0), ("dcx-app-06", 50, 67, 1), ("dcx-app-07", None, None, 1),
         ("dcx-app-02", 50, 83, 2), ("dcx-app-14", 28, 67, 3), ("dcx-app-13", 47, 75.5, 3), ("dcx-app-15", None, None, 4)],
        [f"dcx-app-{i:02d}" for i in (3, 12, 15, 0, 9, 16, 5, 13, 17, 2, 14, 8, 18, 4, 11, 7, 10, 6)],
        "A demo of the dcx app: sign up, verify your identity, set up Face ID, buy bitcoin and track your portfolio",
        [("Sign up for free", "An account in a few taps"), ("Verify your identity", "Done in about two minutes"),
         ("Secure it with Face ID", "Bank-grade security, built in"), ("Buy your first bitcoin", "Pay by card or Apple Pay"),
         ("Watch it grow", "Your whole portfolio in one place")]),
}

CASE_HERO = {   # hero shot under the page title: (image, visible caption or "", alt text)
    "applied-ev-case-study": ("aev-web-home.webp", "", "The Applied EV website home page showing an autonomous vehicle on a work site"),
    "athena-case-study": ("athena-ooh-02.webp", "", "Athena home loans poster on a city street at night"),
    "cover-genius-case-study": ("cover-genius-nyse.webp", "The New York Stock Exchange congratulates Cover Genius on raising US$100m backed by Vista Credit Partners.",
                                "Cover Genius on the New York Stock Exchange screens"),
    "codafication": ("crunchworklaunch-104-1536x1025.webp", "The Codafication team at the Crunchwork launch.", "The Codafication team at the Crunchwork launch", "50% 30%"),
    "hudson-case-study": ("hudson-signage-05.webp", "", "Hudson building signage with the new identity in English and Chinese"),
    "alpha-indigo-case-study": ("ai-brand-02.webp", "", "Alpha Indigo brand book spread: As explorers we love freedom"),
    "otivo-case-study": ("otivo-app-onboarding.webp", "", "Four Otivo app onboarding screens: free financial advice, licensed advisers and Ask Otivo"),
    "task-case-study": ("task-signage-01.webp", "", "The After School Klub van wrapped in the green TASK identity"),
    "strip-tees-case-study": ("matildas-pop-18.webp", "", "A man wearing a Strip Tees Matildas T-shirt", "50% 8%"),
}

STATS = {
    "applied-ev-case-study": ([("$21m", "funding round in 2022, with Suzuki taking a strategic stake"),
                               ("$30.7m", "equity investment from the National Reconstruction Fund"),
                               ("A$40m", "raised in 2026 to scale autonomous vehicles"),
                               ("100", "Blanc Robots going into production with Suzuki"),
                               ("113", "people — up from around 60 when we started")],
                              [("The Driven", "https://thedriven.io/2022/09/13/suzuki-takes-major-stake-in-australian-autonomous-ev-tech-start-up/amp/"),
                               ("National Reconstruction Fund", "https://www.nrf.gov.au/news-and-media-releases/national-reconstruction-funds-first-transport-investment-supports-energy-transition-307-million-equity-stake-applied-electric-vehicles"),
                               ("CleanTechnica", "https://cleantechnica.com/2026/03/13/applied-ev-presses-ahead-with-autonomous-electric-vehicles-in-australia/"),
                               ("Business News Australia", "https://www.businessnewsaustralia.com/articles/applied-ev-to-build-first-100-autonomous-only-logistics-vehicles-in-suzuki-partnership.html")]),
    "athena-case-study": ([("$345m", "in loan applications within a week of launch"), ("$90m", "Series D in 2021 — a record for a locally led round"),
                           ("$6.8bn+", "in home loans settled by late 2025"), ("~20%", "stake acquired by REA Group in 2024")],
                          [("CMO", "https://www.cmo.com.au/article/print/658406/athena-we-re-into-mortgage-bondage/"),
                           ("Broker Daily", "https://brokerdaily.au/lender/15636-athena-announces-90m-funding-round"),
                           ("Your Mortgage", "https://www.yourmortgage.com.au/home-loan-lenders/athena"),
                           ("Savings.com.au", "https://www.savings.com.au/home-loans/lenders/athena-home-loans")]),
    "cover-genius-case-study": ([("US$1.9bn", "valuation after a US$100m raise in 2026"), ("240m", "policies delivered through partner platforms"),
                                 ("+50%", "revenue growth in 2025"), ("200+", "partners, protecting 70m+ customers at checkout"), ("#1", "fastest-growing company in Asia-Pacific (FT, 2020)")],
                                [("Vista Equity Partners", "https://www.vistaequitypartners.com/?p=21933"),
                                 ("Capital Law", "https://www.capitallaw.co.uk/news/congratulations-to-cover-genius/"),
                                 ("Business Wire", "https://www.businesswire.com/news/home/20260714199328/en/")]),
    "codafication": ([("IAG", "selected Crunchwork for its property claims supply chain"), ("Suncorp", "chose Crunchwork for property claims"),
                      ("2024", "winner, Guidewire Insurtech Vanguards Pitch Day"),
                      ("$30m", "valuation as the team tripled in size")],
                     [("CFOtech", "https://cfotech.com.au/story/iag-taps-codafication-s-crunchwork-to-streamline-claims"),
                      ("insuranceNEWS", "https://www.insurancenews.com.au/insurtech/suncorp-chooses-crunchwork-for-property-claims"),
                      ("insuranceNEWS", "https://www.insurancenews.com.au/insurtech/codafication-heads-abroad-as-claims-tech-in-vogue"),
                      ("Business News Australia", "https://www.businessnewsaustralia.com/articles/codafication-scales-up-during-pandemic-to-hit--30m-valuation.html")]),
    "otivo-case-study": ([("833%", "increase in users after the rebrand"), ("400%+", "increase in revenue"),
                          ("89%", "of users act on the advice they receive"), ("92%", "of a super fund client’s members satisfied with their advice"),
                          ("6", "industry awards won in 2026")], []),
    "hudson-case-study": ([("23", "countries the new brand launched in"), ("8", "months from brief to global launch")], []),
    "task-case-study": ([("2013", "founded by two local parents"), ("Dozens", "of school sites across NSW")],
                        [("Wycliffe Christian School", "https://wycliffe.nsw.edu.au/?p=1700")]),
}


FIXED = set()

def stats_strip(slug):
    if slug not in STATS: return ""
    items, srcs = STATS[slug]
    cells = "".join(f'<div class="stat"><span class="stat-value">{v}</span><span class="stat-label">{l}</span></div>' for v, l in items)
    src = (' · '.join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in srcs))
    src_html = f'<p class="stat-sources">Sources: {src}</p>' if src else ""
    return f'<section class="impact"><div class="wrap"><p class="eyebrow">Impact</p><div class="stats">{cells}</div>{src_html}</div></section>'


# ======================= CASE STUDIES =======================
def legacy_case_body(i):
    slug, gallery, client, service, text, colour, img, listed = CASES[i]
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
    if intro:
        for sl, old, new in CORRECTIONS:
            if sl == slug and old in intro: intro = intro.replace(old, new); FIXED.add((sl, old))
    for sl, old, new in CORRECTIONS:
        if sl == slug and old in body: body = body.replace(old, new); FIXED.add((sl, old))
    body = re.sub(r"<h3>(.*?)</h3>", lambda m: f'<h2>{re.sub("</?(strong|b|em|i)>", "", m.group(1)).strip().capitalize()}</h2>', body, flags=re.S)
    qhtml = "".join(f'<figure class="quote"><blockquote>“{html.escape(q)}”</blockquote>'
                    f'{f"<figcaption>{html.escape(w)}</figcaption>" if w else ""}</figure>' for q, w in quotes)
    figs = []
    for it in SRC["galleries"][gallery]:
        t = (it.get("title") or "").strip(); cap = clean(it.get("body") or it.get("excerpt") or "")
        alt = strip_tags(cap)[:140] or t or client
        tag = img_tag(it["assetUrl"], alt)
        if not tag: continue
        if slug in CASE_HERO and f'/{CASE_HERO[slug][0]}"' in tag: continue   # already shown as the hero
        if it.get("scroll"):   # full-length web page shown scrolling inside a 16:9 browser screen
            w, h = DIMS[img_name(it["assetUrl"]) or it["assetUrl"]]
            end = round((1 - (9 / 16) * (w / h)) * 100, 3)
            tag = tag.replace("<img ", f'<img style="--end:-{end}%" ', 1)
            tag = (f'<div class="screen"><div class="screen-bar" aria-hidden="true"><i></i><i></i><i></i></div>'
                   f'<div class="screen-view">{tag}</div></div>')
        fc = (f'<figcaption>{f"<span class=fig-title>{html.escape(t.capitalize() if t.isupper() else t)}</span>" if t else ""}{cap}</figcaption>' if (t or cap) else "")
        figs.append(f"<figure{' class=screen-fig' if it.get('scroll') else ''}>{tag}{fc}</figure>")
    # next project (cycles through listed work; unlisted pages point to the first listed)
    order = [c for c in CASES if c[7]]
    nxt = order[(order.index(CASES[i]) + 1) % len(order)] if listed else order[0]
    light = colour in DARK
    hero_html = APP_HERO.get(slug, "")
    if slug in CASE_HERO:
        h_img, h_cap, h_alt, *h_pos = CASE_HERO[slug]
        h_tag = img_tag(h_img, h_alt, eager=True)
        assert h_tag, f"Missing hero image for {slug}"
        h_tag = h_tag.replace("<img ", '<img fetchpriority="high" ' + (f'style="object-position:{h_pos[0]}" ' if h_pos else ''), 1)
        hero_html = (f'\n<section class="case-hero"><div class="wrap"><figure>{h_tag}'
                     f'{f"<figcaption>{h_cap}</figcaption>" if h_cap else ""}</figure></div></section>')
    return f"""
{page_head(service, client, colour, intro, light)}{hero_html}
{stats_strip(slug)}
<section class="section">
  <div class="wrap case-layout">
    <div class="prose">{body}</div>
    {f'<aside class="quotes">{qhtml}</aside>' if qhtml else ''}
  </div>
</section>
<section class="gallery{' grid' if gallery == 'strip-tees' else ''}">
  <div class="wrap">{''.join(figs)}</div>
</section>
<a class="next-project{' on-dark' if nxt[5] in DARK else ''}" href="{{R}}{nxt[0]}/" style="--c:{nxt[5]}">
  <span class="wrap"><span class="eyebrow">Next project</span><span class="next-title">{nxt[2]} {ARROW}</span></span>
</a>"""


# ---------- consistent case-study template ----------
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "_source"))
from cases import CASE_CONTENT, CHANNELS, FACETS

# logo file in images/logos, brand colour for the "on brand colour" tile, and the logo colour on it
LOGOS = {
    "dcx-case-study": ("dcx", "#00a8d1", "#ffffff"),
    "applied-ev-case-study": ("applied-ev", "#ff0000", "#ffffff"),
    "athena-case-study": ("athena", "#ee2393", "#ffffff"),
    "cover-genius-case-study": ("cover-genius", "#ffe700", "#1c1c1c"),
    "codafication": ("codafication", "#00c8a0", "#ffffff"),
    "hudson-case-study": ("hudson", "#00a3a6", "#ffffff"),
    "alpha-indigo-case-study": ("alpha-indigo", "#3048a0", "#ffffff"),
    "otivo-case-study": ("otivo", "#0064ff", "#ffffff"),
    "task-case-study": ("task", "#ffe500", "#111111"),
}

# animated character bands, shown in the visual language section: slug -> (background, [(file, alt, motion)])
CHARACTERS = {
    "task-case-study": ("#ffe500", [
        ("task-1-fun", "Girl with a ball", "hop"), ("task-2-flexible", "Boy skipping rope", "bounce"),
        ("task-3-educational", "Girl reading a book", "sway"), ("task-4-safe", "Boy with a giant pencil", "sway"),
        ("task-2a-flexible", "Girl doing a handstand", "wobble"), ("task-5-care-before-a", "Girl waving", "wave"),
        ("task-6-care-after", "Girl jumping for joy", "hop"), ("task-7-care-vacation", "Girl leaping", "bounce"),
        ("task-safe-2", "Girl with plaits dancing", "wave")]),
}


def characters(slug):
    bg, kids = CHARACTERS[slug]
    imgs = "".join(f'<img class="kid kid-{m}" style="--i:{k}" src="{{R}}images/task/{f}.svg" alt="{html.escape(a)}" loading="lazy">'
                   for k, (f, a, m) in enumerate(kids))
    return f'<figure class="kids-band" style="--bg:{bg}"><div class="kids">{imgs}</div><figcaption>A cast of hand-drawn kids, brought to life.</figcaption></figure>'


# brand families: logos shown together under the main logo states
FAMILY = {   # slug: (heading, line, [(logo file, label)])
    "cover-genius-case-study": ("One family", "Each brand stands on its own, built from the same shapes, type and angles.",
                                [("cover-genius", "Cover Genius"), ("rental-cover", "RentalCover.com"), ("xcover", "XCover.com")]),
    "hudson-case-study": ("International versions", "One identity for 23 countries, including a version for Chinese audiences.",
                          [("hudson", "Hudson"), ("hudson-sl", "With strapline"), ("hudson-china", "For Chinese audiences")], "brand"),
}

# caption and title for every gallery image, looked up by file name
CAPTIONS = {}
for _g in SRC["galleries"].values():
    for _it in _g:
        _n = img_name(_it["assetUrl"]) or _it["assetUrl"]
        CAPTIONS.setdefault(_n, _it)


def _lum(hx):
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _neutral(hx):
    v = [int(hx[i:i + 2], 16) for i in (1, 3, 5)]
    return max(v) - min(v) < 40


def logo_svg(name, label, variant="colour", fg="#ffffff"):
    mono = os.path.join(ROOT, "images/logos", name + "-mono.svg")
    src = mono if variant in ("black", "white", "brand") and os.path.exists(mono) else os.path.join(ROOT, "images/logos", name + ".svg")
    svg = open(src).read().strip()
    svg = svg.replace('<svg xmlns="http://www.w3.org/2000/svg"', f'<svg role="img" aria-label="{html.escape(label)}" xmlns="http://www.w3.org/2000/svg"', 1)
    if variant == "reversed":     # dark colours turn white; brand colours stay
        svg = re.sub(r'fill="(#[0-9a-f]{6})"', lambda m: 'fill="#ffffff"' if _lum(m.group(1)) < .45 and _neutral(m.group(1)) else m.group(0), svg)
    elif variant in ("black", "white", "brand"):
        col = {"black": "#111111", "white": "#ffffff", "brand": fg}[variant]
        svg = re.sub(r'fill="#[0-9a-f]{6}"', f'fill="{col}"', svg)
    elif variant == "symbol":
        m = re.search(r'data-sym-viewbox="([^"]+)"', svg)
        svg = re.sub(r'viewBox="[^"]+"', f'viewBox="{m.group(1)}"', svg, count=1)
        svg = re.sub(r'<g class="lg-word">.*?</g>', "", svg, flags=re.S)
    elif variant == "anim":       # number every path so CSS can stagger them
        n = [0]
        def num(m):
            n[0] += 1
            return f'<path style="--i:{n[0]}" '
        svg = re.sub(r"<path ", num, svg)
    return svg


def logo_states(slug, client):
    name, bg, fg = LOGOS[slug]
    has_sym = "data-sym-viewbox" in open(os.path.join(ROOT, "images/logos", name + ".svg")).read()
    tiles = [("colour", "Full colour", "#ffffff"), ("reversed", "Reversed", "#141414"),
             ("brand", "On brand colour", bg), ("black", "Mono black", "#f2f0ea"), ("white", "Mono white", "#2b2b2b")]
    if has_sym: tiles.append(("symbol", "Symbol", "#ffffff"))
    cells = "".join(f'<figure class="ls ls-{v}" style="--bg:{b}"><div class="ls-art">{logo_svg(name, f"{client} logo, {l.lower()}", v, fg)}</div>'
                    f'<figcaption>{l}</figcaption></figure>' for v, l, b in tiles)
    anim = (f'<figure class="ls ls-anim" style="--bg:#ffffff"><div class="ls-art">{logo_svg(name, f"{client} logo, animated", "anim")}</div>'
            f'<figcaption>Animated</figcaption></figure>')
    fam = ""
    if slug in FAMILY:
        f_head, f_line, f_items, *f_mode = FAMILY[slug]
        d_var, d_bg = ("brand", bg) if f_mode == ["brand"] else ("reversed", "#141414")
        top = "".join(f'<figure class="ls ls-anim" style="--bg:#ffffff"><div class="ls-art">{logo_svg(n, f"{l} logo", "anim")}</div>'
                      f'<figcaption>{l}</figcaption></figure>' for n, l in f_items)
        dark = "".join(f'<figure class="ls" style="--bg:{d_bg}"><div class="ls-art">{logo_svg(n, f"{l} logo, reversed", d_var, fg)}</div></figure>'
                       for n, l in f_items)
        fam = (f'<div class="ls-family"><h4>{f_head}</h4><p>{f_line}</p>'
               f'<div class="ls-grid">{top}</div><div class="ls-grid">{dark}</div></div>')
    return f'<div class="logo-states">{anim}<div class="ls-grid">{cells}</div>{fam}</div>'


def fig(name, client, sizes="(max-width: 760px) 100vw, 1400px"):
    it = CAPTIONS.get(name, {})
    t = (it.get("title") or "").strip(); cap = clean(it.get("body") or it.get("excerpt") or "")
    alt = strip_tags(cap)[:140] or t or client
    tag = img_tag(name, alt, sizes=sizes)
    assert tag, f"Missing image {name}"
    scroll = it.get("scroll")
    if scroll:
        w, h = DIMS[name]
        end = round((1 - (9 / 16) * (w / h)) * 100, 3)
        tag = tag.replace("<img ", f'<img style="--end:-{end}%" ', 1)
        tag = (f'<div class="screen"><div class="screen-bar" aria-hidden="true"><i></i><i></i><i></i></div>'
               f'<div class="screen-view">{tag}</div></div>')
    fc = (f'<figcaption>{f"<span class=fig-title>{html.escape(t.capitalize() if t.isupper() else t)}</span>" if t else ""}{cap}</figcaption>' if (t or cap) else "")
    return f"<figure{' class=screen-fig' if scroll else ''}>{tag}{fc}</figure>"


def figs(names, client):
    if not names: return ""
    if len(names) == 1:
        return f'<div class="figs one">{fig(names[0], client)}</div>'
    return f'<div class="figs two">{"".join(fig(n, client, "(max-width: 760px) 100vw, 50vw") for n in names)}</div>'


def case_body(i):
    slug, gallery, client, service, text, colour, img, listed = CASES[i]
    if slug not in CASE_CONTENT:
        return legacy_case_body(i)
    C = CASE_CONTENT[slug]
    # intro line from the old page, with corrections applied
    intro = ""
    for b in blocks(slug):
        if b["t"] == "html":
            m = re.match(r"^<h1>(.*?)</h1>", clean(b["v"]), re.S)
            if m: intro = re.sub(r"</?(strong|b|em|i)>", "", m.group(1)); break
    for sl, old, new in CORRECTIONS:
        if sl == slug and old in intro: intro = intro.replace(old, new)
        if sl == slug: FIXED.add((sl, old))
    light = colour in DARK
    hero_html = APP_HERO.get(slug, "")
    if slug in CASE_HERO:
        h_img, h_cap, h_alt, *h_pos = CASE_HERO[slug]
        h_tag = img_tag(h_img, h_alt, eager=True).replace("<img ", '<img fetchpriority="high" ' + (f'style="object-position:{h_pos[0]}" ' if h_pos else ''), 1)
        hero_html = (f'\n<section class="case-hero"><div class="wrap"><figure>{h_tag}'
                     f'{f"<figcaption>{h_cap}</figcaption>" if h_cap else ""}</figure></div></section>')
    sec = lambda n, t: f'<div class="sec-head"><span class="sec-num" aria-hidden="true">{n}</span><h2>{t}</h2></div>'
    glance = (f'<section class="glance"><div class="wrap"><dl>'
              f'<div><dt>Client</dt><dd>{client}</dd></div><div><dt>Sector</dt><dd>{C["sector"]}</dd></div>'
              f'<div><dt>Year</dt><dd>{C["year"]}</dd></div>'
              f'<div class="glance-did"><dt>What we did</dt><dd>{", ".join(C["did"])}</dd></div></dl></div></section>')
    story = (f'<section class="section case-story"><div class="wrap story-grid">'
             f'<div>{sec("01", "The challenge")}<div class="prose">{C["challenge"]}</div></div>'
             f'<div>{sec("02", "Our approach")}<div class="prose">{C["approach"]}</div></div></div></section>')
    facets = []
    for key, label in FACETS:
        if key not in C["brand"]: continue
        txt, imgs = C["brand"][key]
        extra = logo_states(slug, client) if key == "logo" and slug in LOGOS else ""
        if key == "visual" and slug in CHARACTERS: extra = characters(slug)
        if key == "logo" and slug in LOGOS: imgs = []
        tonly = " text-only" if not imgs and not extra else ""
        facets.append(f'<div class="facet facet-{key}{tonly}"><div class="facet-text"><h3>{label}</h3>{txt}</div>{extra}{figs(imgs, client)}</div>')
    if "logo" not in C["brand"] and slug in LOGOS:
        facets.append(f'<div class="facet facet-logo"><div class="facet-text"><h3>Logo</h3></div>{logo_states(slug, client)}</div>')
    brand = (f'<section class="section case-brand"><div class="wrap">{sec("03", "The brand")}'
             f'<p class="section-lead">Strategy first. It shapes the personality, the tone of voice, the visual language and the logo.</p>'
             f'{"".join(facets)}</div></section>')
    chans = []
    hero_img = CASE_HERO.get(slug, [None])[0]
    for key, label in CHANNELS:
        names = [n for n in C["use"].get(key, []) if n != hero_img]
        if names:
            chans.append(f'<div class="channel"><h3>{label}</h3>{figs(names, client)}</div>')
    use = (f'<section class="section case-use"><div class="wrap">{sec("04", "Brand in use")}'
           f'{"".join(chans)}</div></section>') if chans else ""
    stats = ""
    if slug in STATS:
        items, srcs = STATS[slug]
        cells = "".join(f'<div class="stat"><span class="stat-value">{v}</span><span class="stat-label">{l}</span></div>' for v, l in items)
        src = ' · '.join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in srcs)
        stats = f'<div class="stats">{cells}</div>' + (f'<p class="stat-sources">Sources: {src}</p>' if src else "")
    rec = C.get("recognition", [])
    rec_html = (f'<div class="recognition"><h3>Recognition</h3><ul>{"".join(f"<li>{r}</li>" for r in rec)}</ul></div>') if rec else ""
    q_html = "".join(f'<figure class="quote"><blockquote>“{html.escape(q)}”</blockquote><figcaption><strong>{n}</strong><span>{r}</span></figcaption></figure>'
                     for q, n, r in C.get("quotes", []))
    rstyle = ' style="--c:#ff0000;--on:#111111"' if colour == "#111111" else ""   # dark brands: avoid two dark bands in a row
    result = (f'<section class="section case-result"{rstyle}><div class="wrap">{sec("05", "The result")}'
              f'<div class="prose result-lead">{C["result"]}</div>{stats}<div class="result-grid">{rec_html}'
              f'{f"<div class=result-quotes>{q_html}</div>" if q_html else ""}</div></div></section>')
    order = [c for c in CASES if c[7]]
    nxt = order[(order.index(CASES[i]) + 1) % len(order)] if listed else order[0]
    on = "#ffffff" if light else "#111111"
    return f"""<div class="case" style="--c:{colour};--on:{on}">
{page_head(service, client, colour, intro, light)}{hero_html}
{glance}
{story}
{brand}
{use}
{result}
<a class="next-project{' on-dark' if nxt[5] in DARK else ''}" href="{{R}}{nxt[0]}/" style="--c:{nxt[5]}">
  <span class="wrap"><span class="eyebrow">Next project</span><span class="next-title">{nxt[2]} {ARROW}</span></span>
</a></div>"""


for i, c in enumerate(CASES):
    slug, gal = c[0], c[1]
    intro_text = strip_tags(clean(next(b["v"] for b in blocks(slug) if b["t"] == "html")))
    og_img = OG_IMG.get(slug) or CASE_HERO[slug][0] if slug in CASE_HERO or slug in OG_IMG else img_name(SRC["galleries"][gal][0]["assetUrl"])
    page(slug, f"{c[2]} {c[3].lower()}", case_body(i), active="Work", tone="light" if c[5] in DARK else "dark",
         description=intro_text[:155], og={"img": og_img, "eyebrow": c[3], "title": c[2]})

missing = [(a, b[:50]) for a, b, _ in CORRECTIONS if (a, b) not in FIXED]
assert not missing, f"Corrections not applied: {missing}"

# ======================= WORK =======================
work = f"""
<section class="hero hero-work">
  <div class="hero-inner wrap"><p class="eyebrow">Our work</p><h1>New brands built <em>and old brands reborn</em></h1></div>
</section>
<section class="section">
  <div class="wrap"><div class="card-grid">{''.join(card(c) for c in LISTED)}</div></div>
</section>"""
page("work", "Work", work, active="Work", tone="light",
     description="Brand launches and refreshes by M | Academy for dcx, Applied EV, Athena, Cover Genius, Codafication, Hudson, Alpha Indigo, Otivo and TASK.",
     og={"img": "cover-genius-brand-07-e3myp.webp", "eyebrow": "Our work", "title": "New brands built <em>and old brands reborn</em>"})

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

SOFT = "#ece9e3"
t, b = simple("why-us")
b = re.sub(r"<strong>FOCUS</strong>\s*", "", b)
items = re.findall(r"<p>(means .*?)</p>", b, re.S)
rest = re.sub(r"<p>means .*?</p>", "", b, flags=re.S)
focus = "".join(f'<li><span class="focus-num">{n:02d}</span><p><strong>Focus</strong> {txt}</p></li>' for n, txt in enumerate(items, 1))


PEOPLE = [
    # key, name, role, summary, previously, photo, old page slug
    ("rob", "Rob Morrison", "Founder and creative director",
     "Rob has spent more than 25 years creating brands, campaigns and products — as creative director at RBI, 3 mobile and "
     "Cummins&amp;Partners, and leading brand governance across Vodafone Australia. He was named Australian Designer of the Year, "
     "and founded M | Academy in 2015.",
     ["RBI", "Foxtel", "3 mobile", "Vodafone", "Cummins&amp;Partners"], "people-rob.webp", "our-founder"),
    ("lisa", "Lisa Romano", "Digital strategist",
     "Lisa is an award-winning digital product strategist who leads all of M | Academy’s digital strategy projects. "
     "She was Head of Product Strategy and Development at News Corp Australia, helped launch ABC iview, and coaches product teams at General Assembly.",
     ["News Corp Australia", "ABC", "Foxtel", "Destination NSW", "Circle In"], "people-lisa.webp", "our-digital-strategist"),
]
SHOW_PHOTOS = all(p[5] for p in PEOPLE)   # photos appear only when everyone has one, so billing stays equal

def person_media(p):
    if SHOW_PHOTOS: return f'<span class="person-media">{img_tag(p[5], p[1])}</span>'
    return f'<span class="person-media monogram" aria-hidden="true"><span>{"".join(w[0] for w in p[1].split()[:2])}</span></span>'

def redirect(slug, to):
    d = os.path.join(ROOT, slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(
        f'<!DOCTYPE html><html lang="en-AU"><head><meta charset="utf-8"><title>Moved — M | Academy</title>'
        f'<link rel="canonical" href="https://{DOMAIN}/{to}"><meta name="robots" content="noindex">'
        f'<meta http-equiv="refresh" content="0; url=/{to}"></head><body><p><a href="/{to}">This page has moved.</a></p></body></html>\n')

person_bios = {}
for p in PEOPLE:
    _, bio = simple(p[6])
    person_bios[p[0]] = bio.replace("where she up the digital", "where she set up the digital")
people_html = "".join(f"""
<article class="person" id="{p[0]}">
  {person_media(p)}
  <h2 class="person-name">{p[1]}</h2>
  <p class="person-role">{p[2]}</p>
  <p class="person-summary">{p[3]}</p>
  <p class="person-prev"><span>Previously</span> {' · '.join(p[4])}</p>
  <details class="person-bio"><summary>Read {p[1].split()[0]}’s full bio</summary><div class="prose">{person_bios[p[0]]}</div></details>
</article>""" for p in PEOPLE)
page("about", "About", f"""
{page_head("About us", "We build new brands. <em>And breathe new life into old ones.</em>", SOFT, "An independent brand consultancy based in Sydney.")}
<section class="section">
  <div class="wrap split">
    <div><p class="eyebrow">The studio</p><h2 class="display">Two people. <em>Decades of brand building.</em></h2></div>
    <div class="intro-body">
      <p>Founded in 2015, M | Academy brings together creative director Rob Morrison and digital strategist Lisa Romano.</p>
      <p>We’re deliberately small. When you work with us, you work directly with us, from the first conversation to the final rollout.</p>
      <p>Our experience spans advertising, television, publishing, retail and digital products, working with RBI, Foxtel, 3 mobile, Vodafone, Cummins&amp;Partners, News Corp Australia and the ABC.</p>
      <p>We’ve created new brands for Athena, dcx and Alpha Indigo, refreshed established brands like Hudson and reimagined Cover Genius for its next stage of global growth.</p>
      <p><a class="btn" href="{{R}}work/">Explore our work {ARROW}</a></p>
    </div>
  </div>
</section>
<section class="section" id="people">
  <div class="wrap">
    <div class="section-head"><div><p class="eyebrow">The people</p><h2 class="display">The people <em>behind the brands</em></h2></div></div>
    <div class="people-grid">{people_html}</div>
  </div>
</section>""",
     active="We", description="About M | Academy, the Sydney brand consultancy, and the people behind it: Rob Morrison and Lisa Romano.",
     og={"img": "hudson-signage-05.webp", "eyebrow": "About us", "title": "We build new brands. <em>And breathe new life into old ones.</em>"})
redirect("people", "about/")
for p in PEOPLE: redirect(p[6], "about/")

quotes = []
for bb in blocks("testimonials"):
    if bb["t"] == "quote":
        q, _, w = bb["v"].split("#block-")[0].strip().rpartition("—")
        quotes.append((q.strip().strip("“”\" "), re.sub(r"\s+,", ",", w.strip())))
WHY_FOCUS = [
    ("Focus on you", "Your brand isn’t competing with a hundred others for our attention. We deliberately take on fewer projects so we can give more to yours."),
    ("Focus on your budget", "You’re paying for strategy, ideas and design. Not unnecessary overheads or a fancy reception desk. More of your budget goes towards the work that matters."),
    ("Focus on your brand", "We spend our time thinking about your brand, not managing an agency, sitting in internal meetings or choosing the new kitchen cabinets."),
    ("Focus on listening", "You talk directly to the people doing the work. We listen, ask questions and work closely with you. Nothing gets lost in translation."),
    ("Focus on experience", "The people you meet on day one bring decades of experience to every stage of your project. We don’t pitch with the A-team and deliver with the B-team."),
    ("Focus on results", "Fewer processes, fewer approvals and fewer hoops to jump through. More time for good thinking, great ideas and better results."),
]
TESTIMONIALS = [
    ("We were delighted to work with Rob. Not only was his work excellent, he was a pleasure to work with — consultative, creative, responsive, timely and strategic.",
     "Katy Knowles", "Chief Marketing Officer, APAC, Hudson"),
    ("Rob has been amazing and we’re thrilled with the outcome. We can’t wait to launch the new brand!",
     "Esse Turnbull", "Experience Director, Athena"),
    ("We engaged M | Academy to assist us with a company-wide brand and visual identity refresh. Rob’s understanding of branding, and his ability to extract our DNA, Vision and Purpose from multiple stakeholders (including our founders) was first class. He then worked with our marketing and design functions to translate that into our newly refreshed visual identity. We couldn’t have been happier with the process and outcome that was provided by M | Academy.",
     "Luke Targett", "Head of Marketing, Cover Genius"),
]
focus = "".join(f'<li><span class="focus-num">{n:02d}</span><h3 class="focus-title">{t}</h3><p>{d}</p></li>' for n, (t, d) in enumerate(WHY_FOCUS, 1))
page("why-us", "Why choose us", f"""
{page_head("Why choose us", "Small by choice. <em>Big on results.</em>", SOFT)}
<section class="section"><div class="wrap narrow prose">
<p>By keeping our studio small, we can give your brand more of our time, attention and experience, without the unnecessary layers of a big agency. No fancy offices or boardrooms with a view. Just fresh thinking, great ideas and something we believe every brand deserves: focus.</p></div>
<div class="wrap"><ol class="focus-list">{focus}</ol></div></section>
<section class="section" id="testimonials">
  <div class="wrap">
    <div class="section-head"><div><p class="eyebrow">Testimonials</p><h2 class="display">Kind words <em>from our clients</em></h2></div></div>
    <div class="testimonial-grid">{''.join(f'<figure class="quote"><blockquote>“{q}”</blockquote><figcaption><strong>{n}</strong><span>{r}</span></figcaption></figure>' for q, n, r in TESTIMONIALS)}</div>
  </div>
</section>""",
     active="Why", description="Small by choice, big on results: why a focused brand consultancy delivers, and what clients including Hudson, Athena and Cover Genius say about M | Academy.",
     og={"img": "athena-ooh-02.webp", "eyebrow": "Why choose us", "title": "Small by choice. <em>Big on results.</em>"})
redirect("testimonials", "why-us/#testimonials")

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
  <p class="form-note">We’ll reply within a couple of business days. We only use your details to respond to your enquiry. <a href="{{R}}privacy/">Privacy policy</a></p>
</form>"""
page("contact-us", "Contact", f"""
{page_head("Contact", "Let’s talk <em>about your brand</em>", SOFT, "Whether you’re launching something new or breathing life into something old, we’d love to hear about it.")}
<section class="section"><div class="wrap narrow">{contact_form}</div></section>""", active="Contact",
     description="Tell M | Academy about your brand. A Sydney brand consultancy creating new brands and resuscitating old ones.",
     og={"img": "phone-07.webp", "eyebrow": "Start a project", "title": "Let’s talk <em>about your brand.</em>"})

page("contact-us/thanks", "Thanks", f"""
{page_head("Message sent", "Thanks — we’ve got your message", SOFT, "We’ll be in touch within a couple of business days. In the meantime, have a look through some recent work.")}
<section class="section"><div class="wrap narrow"><a class="btn" href="{{R}}work/">See our work {ARROW}</a> <a class="btn btn-ghost" href="{{R}}">Back to home</a></div></section>""",
     description="Thanks for getting in touch with M | Academy.")
PAGES_BUILT.remove("contact-us/thanks")

# ======================= Privacy =======================
page("privacy", "Privacy policy", f"""
{page_head("Privacy", "Privacy <em>policy</em>", SOFT, "How M | Academy handles the information you share with us.")}
<section class="section"><div class="wrap narrow prose">
<p><strong>Last updated:</strong> 13 December 2026</p>
<h2>Who we are</h2>
<p>This website is run by M | Academy Pty Ltd (ACN 667 847 967), a brand consultancy based in Sydney, Australia. We respect your privacy and handle personal information in line with the Australian Privacy Principles.</p>
<h2>What we collect</h2>
<p>When you send us an enquiry, we collect your name, email address, company (if you give it), the kind of project you’re interested in and your message. {"Beyond anonymous visit counts (see below), we" if CF_BEACON_TOKEN else "We"} don’t collect anything else about you through this website, and we don’t use advertising or tracking cookies.</p>
{"<p>We use Cloudflare Web Analytics to count visits and see which pages are popular. It doesn’t use cookies, doesn’t track you across other sites and doesn’t identify you personally.</p>" if CF_BEACON_TOKEN else ""}
<h2>How we use it</h2>
<p>We only use your details to reply to your enquiry and talk with you about your project. We won’t sell, rent or trade your information, and we won’t add you to a mailing list without asking.</p>
<h2>Who handles it</h2>
<p>Our contact form is processed by FormSubmit (formsubmit.co), which delivers your message to our inbox by email. The website is hosted on GitHub Pages. Like most online services, these providers may store data outside Australia and keep standard technical logs, such as IP addresses, for security.</p>
<h2>How long we keep it</h2>
<p>We keep enquiries only for as long as we need them to respond and to manage any work that follows.</p>
<h2>Your choices</h2>
<p>You can ask to see, correct or delete the personal information we hold about you by sending a request through our <a href="{{R}}contact-us/">contact form</a>. If you’re not happy with how we’ve handled your information, you can also contact the <a href="https://www.oaic.gov.au/" rel="noopener">Office of the Australian Information Commissioner</a>.</p>
</div></section>""", description="How M | Academy collects, uses and protects the information you share through this website.")

# ======================= 404, sitemap, misc =======================
page("404-tmp", "Page not found", f"""
{page_head("404", "This page has wandered off", SOFT, "The link may be old, or the page may have moved.")}
<section class="section"><div class="wrap narrow"><a class="btn" href="/">Back to home {ARROW}</a> <a class="btn btn-ghost" href="/work/">See our work</a></div></section>
<script>/* old Squarespace galleries and pages: send visitors to the matching page */
(function(){{var m={{"athena":"athena-case-study","otivo":"otivo-case-study","cover-genius":"cover-genius-case-study","alpha-indigo":"alpha-indigo-case-study",
"hudson-rebrand":"hudson-case-study","codafication-gallery":"codafication","task":"task-case-study","strip-tees":"strip-tees-case-study","clients":"work",
"dcx":"dcx-case-study","applied-ev":"applied-ev-case-study","blog":"","cart":"","search":"","contact":"contact-us","about-us":"about"}};
var seg=location.pathname.split("/").filter(Boolean)[0]||"";if(seg in m)location.replace("/"+(m[seg]?m[seg]+"/":""));}})();</script>""")
PAGES_BUILT.remove("404-tmp")
os.replace(f"{ROOT}/404-tmp/index.html", f"{ROOT}/404.html"); os.rmdir(f"{ROOT}/404-tmp")
s = open(f"{ROOT}/404.html").read().replace('href="../', 'href="/').replace('src="../', 'src="/')
open(f"{ROOT}/404.html", "w").write(s)

# old Squarespace gallery addresses: permanent redirect pages to the matching case study
OLD_PATHS = {"athena": "athena-case-study", "otivo": "otivo-case-study", "cover-genius": "cover-genius-case-study",
             "alpha-indigo": "alpha-indigo-case-study", "hudson-rebrand": "hudson-case-study", "codafication-gallery": "codafication",
             "task": "task-case-study", "strip-tees": "strip-tees-case-study", "clients": "work"}
for old, new in OLD_PATHS.items():
    os.makedirs(f"{ROOT}/{old}", exist_ok=True)
    open(f"{ROOT}/{old}/index.html", "w").write(
        f'<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>Moved</title>'
        f'<link rel="canonical" href="https://{DOMAIN}/{new}/"><meta name="robots" content="noindex">'
        f'<meta http-equiv="refresh" content="0; url=/{new}/"><script>location.replace("/{new}/")</script></head>'
        f'<body><p>This page has moved to <a href="/{new}/">{DOMAIN}/{new}/</a>.</p></body></html>\n')

open(f"{ROOT}/CNAME", "w").write(DOMAIN + "\n")
open(f"{ROOT}/assets/favicon.svg", "w").write(FAVICON)
open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>https://{DOMAIN}/{u + '/' if u else ''}</loc></url>\n" for u in PAGES_BUILT) + "</urlset>\n")
open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
print("built", len(PAGES_BUILT), "pages:", ", ".join(p or "home" for p in PAGES_BUILT))
