"""Builds the static M | Academy site into /home/claude/site."""
import os, html

OUT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "macademy.com.au"
CONTACT_EMAIL = ""   # <-- add the contact email address here, e.g. "name@macademy.com.au"
CONTACT_PHONE = ""   # <-- optional phone number

FOOTER_LINKS = [
    ("Recent projects", "work/"), ("About us", ""), ("Why choose us", "why-us/"),
    ("Our founder", "our-founder/"), ("Our digital strategist", "our-digital-strategist/"),
    ("Testimonials", "testimonials/"), ("Contact", "contact-us/"),
]

MARK = """<svg class="mark" viewBox="0 0 722 390" aria-hidden="true">
<g class="p-dark"><polygon points="0,130 112,0 112,260 0,390"/><polygon points="122,0 234,130 234,390 122,260"/>
<polygon points="244,130 356,0 356,260 244,390"/><polygon points="366,0 478,130 478,390 366,260"/></g>
<g class="p-light"><polygon points="488,130 600,0 600,260 488,390"/><polygon points="610,0 722,130 722,390 610,260"/></g></svg>"""


def page(slug, title, body, *, nav_active=None, header_over=False, description=""):
    depth = slug.count("/") + (1 if slug else 0)
    r = "../" * depth  # relative root so it works on github.io/<repo>/ and on the custom domain
    def href(p): return r + p if (r + p) else "./"
    nav = "".join(
        f'<a href="{href(p)}"{" aria-current=\"page\"" if nav_active == k else ""}>{k}</a>'
        for k, p in (("We", ""), ("Work", "work/")))
    foot = "".join(f'<a href="{href(p)}">{t}</a>' for t, p in FOOTER_LINKS)
    full_title = f"{title} — M | Academy" if title else "M | Academy — Words. Pictures. Brands."
    desc = description or "Sydney-based brand consultancy creating new brands and resuscitating old ones."
    doc = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="https://{DOMAIN}/{slug + '/' if slug else ''}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="https://{DOMAIN}/images/hero-home.jpg">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Old+Standard+TT:ital@0;1&display=swap" rel="stylesheet">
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
    d = os.path.join(OUT, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(doc)


def paras(text, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "\n".join(f"<p{c}>{t.strip()}</p>" for t in text.strip().split("\n\n"))


# ---------------- Home ----------------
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
      <p>Along the way we’ve won several major awards including Australian Designer Of The Year, however our true measure of success is being able to positively transform our clients’ brands by getting to the heart of <strong>WHO</strong> they are, <strong>WHAT</strong> they do, and <strong>WHY</strong> they do it.</p>
      <h3 class="label" style="margin-top:2em">Our specialties include:</h3>
      <ul class="specialties">{''.join(f'<li>{s}</li>' for s in SPECIALTIES)}</ul>
    </div>
  </div>
</section>
<section class="clients">
  <div class="wrap">
    <h2 class="label">Our clients</h2>
    <img src="{{R}}images/clients.png" width="1920" height="570" alt="Client logos: Alpha Indigo, ALDI, Arena, Athena, Codafication, Cover Genius, CP, Crunchwork, Design for Deviants, Royal Ace, Fireglow, Foxtel, Greenr, Hudson, Lifestyle, Napoleonic, O, Otivo, Rental Cover, Simon Says, Sokkah Aid, Strip Tees, Sydney FC, Talking2Morrow, Task, Telstra, Tomorrows, UNSW, Urban Grow, XCover" loading="lazy">
  </div>
</section>"""
page("", "", home, nav_active="We", header_over=True)

# ---------------- Work ----------------
CASES = [
    ("Athena brand launch", "We designed a new identity and accompanying visual language for Australia’s newest home loan lender <em>Athena</em>.",
     ("img", "work-athena-bus.jpg", "Athena bus wrap: Free yourself from mortgage bondage"), "athena-case-study/"),
    ("Cover Genius brand refresh", "We developed a new brand strategy, then revamped the entire global identity for the international insurance powerhouse <em>Cover Genius</em>.",
     ("img", "work-cover-genius.jpg", "Rental Cover street poster from the Cover Genius identity"), None),
    ("Codafication brand strategy", "Not only did we unleash a new brand strategy, we developed a new identity, tone of voice, and go-to-market strategy for Codafication’s latest product offering <em>Crunchwork</em>.",
     ("logo", "logo-crunchwork.png", "Crunchwork logo", "#2b2f3a"), None),
    ("Hudson brand refresh", "We overhauled Hudson’s entire global brand, bringing them firmly into the 21st century.",
     ("logo", "logo-hudson.png", "Hudson logo", "#1f3b4d"), None),
    ("Alpha Indigo brand launch", "We established a new brand structure, then created a unique identity for the artificial intelligence agency <em>Alpha Indigo</em>.",
     ("logo", "logo-alpha-indigo.png", "Alpha Indigo logo", "#2e2a6b"), None),
    ("Otivo rebrand", "We created a new brand strategy, new name, tone of voice and visual language for <em>Otivo</em> — Australia’s fastest-growing Financial Advice firm.",
     ("logo", "logo-otivo.png", "Otivo logo", "#0f6f73"), None),
]
items = []
for label, text, media, link in CASES:
    if media[0] == "img":
        m = f'<div class="media"><img src="{{R}}images/{media[1]}" alt="{media[2]}" loading="lazy"></div>'
    else:
        m = f'<div class="media logo-tile" style="background:{media[3]}"><img src="{{R}}images/{media[1]}" alt="{media[2]}" loading="lazy"></div>'
    btn = f'<a class="btn" href="{{R}}{link}">Read more</a>' if link else ""
    items.append(f'<article class="case"><div><p class="label">{label}</p><h2>{text}</h2>{btn}</div>{m}</article>')
work = f"""
<section class="hero work" aria-label="Introduction">
  <div class="wrap"><h1>Words.<br>Pictures.<br>Brands.</h1></div>
</section>
<section>
  <div class="wrap">
    {'<hr class="rule">'.join(items)}
  </div>
</section>"""
page("work", "Work", work, nav_active="Work", header_over=True,
     description="Recent brand launches and refreshes by M | Academy: Athena, Cover Genius, Codafication, Hudson, Alpha Indigo and Otivo.")

# ---------------- Athena case study ----------------
AWARDS = [
    ("2020", "Canstar Innovation Excellence Award | Investment Variable Home Lender of the Year"),
    ("2020", "Mozo Experts Choice Awards — Best Home Loans | Experts Choice Award — Best Home Loan Innovation"),
    ("2020", "Finnies — Emerging FinTech Organisation of the Year | Excellence in Consumer Lending"),
    ("2020", "Annual Australian FinTech Awards — Best Bank and Non-Bank Collaboration"),
    ("2020", "RateCity Awards — Best New Home Loan, Best Variable Home Loan 2020 | Best Investment Variable Home Loan"),
    ("2021", "Canstar Investment Variable Home Lender of the Year"),
    ("2021", "Mozo Experts Choice Awards — Best Home Loans | Experts Choice Award — Best Home Loan Innovation"),
    ("2021", "AFR BOSS Most Innovative Company | Most Innovative Banking, Superannuation &amp; Financial Services Company"),
    ("2021", "FinTech Organisation of the Year | Excellence in Consumer Lending | Female Fintech Leader of the Year"),
    ("2021", "RateCity Awards — Best Refinance Home Loan 2021"),
]
GALLERY = [
    ("athena-logo.png", "Athena logo", "Athena logo", "Athena’s logo was inspired by many things… a big bold ‘A’ for ‘Awesome’ and the promise of new beginnings. Origami that created something extraordinary from the ordinary. An arrow that pointed to financial freedom. Rays of light that illuminated a better way. The spirit of Athena — fierce yet friendly and feminine. A hand placed firmly on her heart. Modern, bold and full of human energy. Dynamic and different. Fearless with feeling."),
    ("athena-logo-grid.jpg", "Athena logo repeated on a deep purple background", "Athena logo", "We built a dynamic colour palette to ensure the logo always stands out."),
    ("athena-stationery.jpg", "Athena letterhead, notebook, business cards and envelope", "Athena stationery", "We created a set of stationery that was big, bold, and completely ‘<em>Athena</em>’."),
    ("athena-brand-book.jpg", "Athena Brand Guidelines book, October 2018", "Athena brand book", "To help bed-in the new brand, we developed a detailed set of guidelines that captured all the rules to govern how to use the logo, tone of voice, colour, photography, illustration and typography."),
    ("athena-welcome-cover.jpg", "Welcome pack cover: Athena’s home loan hacks", "Athena’s welcome pack", "We designed the entire welcome pack for new customers to introduce them to Athena’s products and services."),
    ("athena-welcome-spread.jpg", "Spread from inside the Athena welcome pack", "Athena’s welcome pack", "Here are a couple of pages from inside the welcome pack."),
    ("athena-bus.jpg", "Athena bus wrap: Free yourself from mortgage bondage", "Athena bus wrap", "You don’t see many buses wrapped in chains. With thanks to <a href=\"https://theroyals.com.au/\"><strong>The Royals</strong></a>, the new brand really <em>pops</em> in the real world."),
    ("athena-tshirt.jpg", "Charcoal Athena t-shirt with the pink and red brand device", "Athena t-shirts", "Athena’s logo and brand device looked so good we developed some t-shirts for the team to wear."),
    ("athena-team.jpg", "The Athena team on the steps wearing Athena t-shirts", "Athena t-shirts", "In fact they loved the logo so much, you rarely see the Athena team wearing anything else!"),
    ("athena-ooh.jpg", "Athena street poster: Some things are meant to last forever. A mortgage isn’t one of them.", "Colours that pop!", "The new brand made a splash in out-of-home advertising."),
    ("athena-website.jpg", "Athena pre-launch website on a tablet", "Athena web site", "To help build awareness of the impending launch, the amazing team at <a href=\"https://www.s1t2.com.au/\"><strong>Story 1st Technology 2nd</strong></a> created this cool site."),
]
gal = "\n".join(
    f'<figure><img src="{{R}}images/{f}" alt="{html.escape(a, quote=True)}" loading="lazy"><figcaption><p class="label">{l}</p><p>{c}</p></figcaption></figure>'
    for f, a, l, c in GALLERY)
athena = f"""
<div class="wrap narrow page-head">
  <p class="label">Athena brand launch</p>
  <h1>Athena</h1>
</div>
<section style="padding-top:40px">
  <div class="wrap narrow prose">
    <p class="big">Athena are Australia’s newest home loan lender, offering great value in a refreshingly up-front and innovative way.</p>
    <h2>The challenge</h2>
    <p>Despite developing a robust brand strategy and a punchy tone of voice by <a href="http://thedefinery.biz/">The Definery</a>, Athena’s journey towards a new visual identity was a little stop-start. Over a period of 12 months, they hired a number of design agencies who produced several concepts, however none of them quite hit the mark. While the designs were many and varied, there was a disconnect between the existing brand strategy and the look and feel. Whereas the brand strategy was provocatively different, the designs felt too safe, static and conventional.</p>
    <p>At its heart, Athena’s new visual identity needed to be a perfect evocation of the bold new brand strategy — not just a pretty looking series of designs.</p>
    <p>So Athena took the brave step of throwing everything out, and starting again with a clean slate.</p>
    <h2>The brief</h2>
    <p>We were tasked with creating a new logo and visual language that brought Athena’s brand strategy to life. It had to scream ‘ATHENA IS THE GAME-CHANGING GODDESS OF GOOD STUFF’ by being transformative, bold, human, free-flowing and different.</p>
    <h2>Our approach</h2>
    <p>With a fixed launch date, we knew we had to approach this project in a different way. So we set up a series of ‘agile’ bi-weekly meetings where we presented our concepts to the core executive team. This enabled us to make super quick decisions on the fly, allowing us to fast-track our deliverables without losing quality.</p>
    <p>Once we established our engagement model, we fully immersed ourselves in Athena’s brand, products, and the wider industry to create a detailed visual audit.</p>
    <p>Next we created a simple set of design principles based on the existing brand strategy and tone of voice. We used this as both a practical guide to help shape what we did, as well as a rational platform to gauge our ongoing success.</p>
    <p>From there we developed a series of conceptual prototypes that brought the brand to life. Each prototype was built around an original logo concept, and included digital, stationery, and advertising examples.</p>
    <p>Lastly, we clarified everything and created a series of rules and guidelines to help Athena and their partners create, and govern their brand.</p>
    <h2>The result</h2>
    <p>Over an intensive five-month period, we delivered a brand new identity and accompanying visual language that propelled Athena into the big time, enabling them to generate over $345 million in applications in just under a week after the launch.</p>
    <p>Later that year they raised $70 million — the largest ever Australian-led venture capital round. In May 2021, Athena broke their own venture capital record by raising a further $90 million.</p>
    <h2>Recognition</h2>
    <ul class="awards">{''.join(f'<li><b>{y}</b>{t}</li>' for y, t in AWARDS)}</ul>
    <figure class="quote" style="margin-top:64px;border-top:1px solid #ddd;padding-top:56px">
      <blockquote>“Rob has been amazing and we’re thrilled with the outcome. We can’t wait to launch the new brand!”</blockquote>
      <figcaption>— Esse Turnbull, Experience Director, Athena</figcaption>
    </figure>
  </div>
</section>
<section class="gallery" style="padding-top:0">
  <div class="wrap">
{gal}
  </div>
  <div class="wrap narrow" style="text-align:center"><a class="btn" href="{{R}}work/">Back to work</a></div>
</section>"""
page("athena-case-study", "Athena brand launch", athena, nav_active="Work",
     description="How M | Academy created Athena's identity and visual language, helping generate over $345 million in applications in under a week.")

# ---------------- Why us ----------------
FOCUS = [
    "<strong>FOCUS</strong> means you and your brand don’t compete with a hundred others for our attention. We’re 100% yours.",
    "<strong>FOCUS</strong> means you won’t discover any miscellaneous names or superfluous overhead on your invoice. The only name you’ll see on our bill is ‘M | Academy’.",
    "<strong>FOCUS</strong> means we don’t have 20 staff to manage, get scheduled to attend meaningless meetings, or get drafted in to choose the new kitchen cabinets on level 14. We think, breathe and ‘do’ your brand.",
    "<strong>FOCUS</strong> means when you say something, we listen. We do this by being in the room with you. Or being on the phone with you. Or reading an email from you. This means nothing ever gets lost in translation.",
    "<strong>FOCUS</strong> means we do everything, and we mean EVERYTHING. No off-loading work to less-experienced juniors. As Bryan Adams sang, ‘Everything I do, I do it for you.’",
    "<strong>FOCUS</strong> means less processes, fewer internal approvals, and zero roadblocks. All of which add up to a simpler, better, and more targeted solution.",
]
why = f"""
<div class="wrap narrow page-head"><p class="label">Why choose us</p><h1>Why going small can provide BIG results…</h1></div>
<section style="padding-top:48px"><div class="wrap narrow focus">
<p class="lead" style="margin-bottom:1.4em">While we don’t have a big fancy office, or a gaggle of graduates to get you coffee, we do have something the big guys don’t… <strong>focus</strong>.</p>
{''.join(f'<p>{p}</p>' for p in FOCUS)}
</div></section>"""
page("why-us", "Why choose us", why, description="Why a boutique brand consultancy delivers big results: focus.")

# ---------------- Founder ----------------
founder_text = """
Cutting his teeth in the 90s as a creative in Portland and San Francisco, Rob returned to Australia as the Creative Director of RBI — one of Australia’s largest publishers in 1999 — where he launched countless magazines and websites, and won several major awards including Australian Designer of the Year.

After a stint with Foxtel rolling out their brand and customer retention programmes (where he picked up his first Promax Award), Rob was appointed Creative Director of 3 mobile where he helped create some of the world’s most innovative mobile sites and applications.

After Vodafone merged with 3 mobile, Rob became responsible for the brand governance throughout Vodafone Australia. He also founded a successful in-house agency, responsible for the design of all 21,000+ stores, as well as launching hundreds of campaigns both nationally and internationally — including the successful launch of Vodafone’s 4G network.

In 2011 he was invited to be an Advisory Board Member to the B-Change charity — a finalist in Fast Company’s World-Changing Ideas Awards in 2017.

In 2015, Rob was appointed Creative Director of Cummins&amp;Partners (Australian Agency of the Year) where he led the creative on campaigns appearing on TV, out-of-home, and through-the-line.

In late 2015, Rob launched the M | Academy, a boutique branding agency specialising in creating new brands and resuscitating old ones for clients such as ALDI, Otivo, Connecta, Alpha Indigo, Athena, Cover Genius, Hudson, Telstra, Sydney FC, and the University of NSW.

With over 25 years of experience, Rob is one of the leading creatives in Australia and has worked with some of the world’s most iconic brands including Apple, Nike, Cricket Australia, Vodafone, Channel 10, 3 mobile, Foxtel, Hewlett-Packard, and BP.
"""
founder = f"""
<div class="wrap narrow page-head"><p class="label">Our founder · Rob Morrison</p><h1>A focus on quality</h1></div>
<section style="padding-top:48px"><div class="wrap narrow prose">{paras(founder_text)}</div></section>"""
page("our-founder", "Our founder", founder, description="Rob Morrison, founder of M | Academy, has over 25 years of experience with brands including Apple, Nike, Vodafone and Foxtel.")

# ---------------- Digital strategist ----------------
lisa_text = """
Lisa Romano is an award-winning digital product expert and strategist with a peerless history in leading digital transformation initiatives and driving successful product launches for a number of high-profile brands. This experience has made her an excellent addition to the team at M | Academy, where she leads all digital strategy projects. She also currently juggles her time at General Assembly where she coaches teams of up to 20 students across all facets of the product life cycle.

Lisa’s extensive career also encompassed significant roles in media, serving at News Corp Australia as Head of Product Strategy and Development, where she led projects that propelled the company to reach over 14 million users across 20 brands. She crafted the product strategy and roadmap for large-scale projects, including a video platform rebuild, a native advertising network, a global podcast network, and various AI experiments. She was also integral to the success of news.com.au, making it the number-one news site in Australia. Her achievements included revamping the mobile site, creating audio news services on Google Home and Alexa, a news chatbot, and engaging content partnerships.

Prior to that, Lisa was part of ABC’s strategic development team, playing a pivotal role in several successful projects such as the launch of ABC iView and the creation of AIMIA award-winning Roco iTV, the first interactive TV app. Her work included writing CMS requirements, conducting user research, planning content and workflows, negotiating streaming contracts and budgets, and presenting to ABC management. She was also involved in innovative projects like ABC’s ‘Second Life Island’ and a 3D mapping interactive of Gallipoli.

Before the ABC, Lisa worked for Foxtel, where she set up the digital presence for The LifeStyle Channel from scratch, including a custom CMS and CRM platform, managing P&amp;L, and overseeing digital marketing campaigns.

Lisa also worked as a Senior Product Manager and Consultant at Circle In, where she developed strategies for a highly successful HR tech startup catering to enterprise clients like Atlassian, Estee Lauder, and Coca-Cola.

Lisa has a strong history that spans across government sectors too. At Destination NSW, she managed and executed digital projects that reshaped tourism experiences in Sydney. She led innovative projects like the Sydney 360 travel experience and the redevelopment of 17 international sites.

Throughout her career, Lisa Romano’s accomplishments span numerous industries, positioning her as an esteemed professional in digital product management and strategy. Her depth of knowledge and hands-on experience has made her one of the leading digital thinkers in Australia.
"""
lisa = f"""
<div class="wrap narrow page-head"><p class="label">Our digital strategist</p><h1>Lisa Romano</h1></div>
<section style="padding-top:48px"><div class="wrap narrow prose">{paras(lisa_text)}</div></section>"""
page("our-digital-strategist", "Our digital strategist", lisa, description="Lisa Romano leads digital strategy at M | Academy.")

# ---------------- Testimonials ----------------
QUOTES = [
    ("We were delighted to work with Rob. Not only was his work excellent, he was a pleasure to work with — consultative, creative, responsive, timely and strategic.", "Katy Knowles, Chief Marketing Officer, APAC Hudson"),
    ("Rob has been amazing and we’re thrilled with the outcome. We can’t wait to launch the new brand!", "Esse Turnbull, Experience Director, Athena"),
    ("We engaged M | Academy to assist us with a company-wide brand and visual identity refresh. Rob’s understanding of branding, and his ability to extract our DNA, Vision and Purpose from multiple stakeholders (including our founders) was first class. He then worked with our marketing and design functions to translate that into our newly refreshed visual identity. We couldn’t have been happier with the process and outcome that was provided by M | Academy.", "Luke Targett, Head of Marketing, Cover Genius"),
    ("Awesome work! It’s been great fun working with M | Academy.", "Chris Bayley, Co-Founder &amp; CEO, Cover Genius"),
    ("Rob was SO good!! Very inspiring and made us re-evaluate how we approach design, branding, content and overall brand image!", "Laura Pollard, General Manager, Orange Line"),
]
testi = f"""
<div class="wrap narrow page-head"><p class="label">Testimonials</p><h1>Kind words.</h1></div>
<section style="padding-top:48px"><div class="wrap narrow">
{''.join(f'<figure class="quote"><blockquote>“{q}”</blockquote><figcaption>— {w}</figcaption></figure>' for q, w in QUOTES)}
</div></section>"""
page("testimonials", "Testimonials", testi, description="What clients including Hudson, Athena and Cover Genius say about M | Academy.")

# ---------------- Contact ----------------
lines = []
if CONTACT_EMAIL: lines.append(f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>')
if CONTACT_PHONE: lines.append(f'<a href="tel:{CONTACT_PHONE.replace(" ", "")}">{CONTACT_PHONE}</a>')
contact = f"""
<div class="wrap narrow page-head"><p class="label">Contact</p><h1>Let’s talk about your brand.</h1></div>
<section style="padding-top:48px"><div class="wrap narrow contact-card">
<p>Based in Sydney, Australia.</p>
{'<p>' + '<br>'.join(lines) + '</p>' if lines else '<!-- Add CONTACT_EMAIL / CONTACT_PHONE in build.py -->'}
</div></section>"""
page("contact-us", "Contact", contact, description="Get in touch with M | Academy, Sydney.")

# ---------------- 404, CNAME, misc ----------------
page("404-tmp", "Page not found", """
<div class="wrap narrow page-head"><p class="label">404</p><h1>This page has wandered off.</h1></div>
<section style="padding-top:48px"><div class="wrap narrow"><a class="btn" href="/">Back home</a></div></section>""")
os.replace(f"{OUT}/404-tmp/index.html", f"{OUT}/404.html"); os.rmdir(f"{OUT}/404-tmp")
# 404 lives at the root, so fix its relative paths
s = open(f"{OUT}/404.html").read().replace('href="../', 'href="/').replace('src="../', 'src="/')
open(f"{OUT}/404.html", "w").write(s)

open(f"{OUT}/CNAME", "w").write(DOMAIN + "\n")
open(f"{OUT}/.nojekyll", "w").write("")
open(f"{OUT}/assets/favicon.svg", "w").write(MARK.replace('class="mark" ', 'xmlns="http://www.w3.org/2000/svg" ')
    .replace('class="p-dark"', 'fill="#231f20"').replace('class="p-light"', 'fill="#b8b8b8"').replace(' aria-hidden="true"', ''))
urls = ["", "work/", "athena-case-study/", "why-us/", "our-founder/", "our-digital-strategist/", "testimonials/", "contact-us/"]
open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>https://{DOMAIN}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
print("built")
