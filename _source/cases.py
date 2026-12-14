"""Structured case-study content. Every case study follows the same order:

  At a glance → The challenge → Our approach → The brand (strategy, personality,
  tone of voice, visual language, logo) → Brand in use (by channel) → The result.

Images are referenced by their file name in images/orig; captions come from the
gallery entries in content.json, so each image only needs naming here once.
"""

# Channel order for "Brand in use". Each case only shows the channels it has.
CHANNELS = [
    ("digital", "Website and app"),
    ("social", "Social media"),
    ("advertising", "Advertising"),
    ("presentations", "Presentations"),
    ("documents", "Documents and brand books"),
    ("stationery", "Stationery"),
    ("signage", "Signage and environments"),
    ("merchandise", "Merchandise"),
    ("world", "Out in the world"),
]

FACETS = [
    ("strategy", "Brand strategy"),
    ("personality", "Personality"),
    ("voice", "Tone of voice"),
    ("visual", "Visual language"),
    ("naming", "Naming"),
    ("logo", "Logo"),
]

CASE_CONTENT = {
    "dcx-case-study": {
        "sector": "Cryptocurrency exchange",
        "year": "2024",
        "did": ["Brand strategy", "Personality", "Tone of voice", "Visual identity", "Logo", "Website and app", "Institutional platform"],
        "challenge": """<p>Cryptocurrencies have been around for more than a decade, but a lack of clarity about how they work, poorly executed exchange sites and fears of fraud have put many Australians off.</p>
<p>dcx saw an opportunity the rest of the category had ignored: everyday Australian families. The strategy was to be the safe, family-friendly exchange — buying crypto should feel as familiar and dependable as banking with the big bank down the road. They needed a creative partner to define the new brand, the website and the marketing collateral to launch it.</p>""",
        "approach": """<p>We started with why, distilling the brand into a single purpose and a promise to match. From there we built the strategic foundations, the personality and the tone of voice, then designed an identity and visual language that could stretch from a consumer app to an institutional trading platform.</p>""",
        "brand": {
            "strategy": ("<p>A single purpose — <strong>liberating investments for everyone</strong> — and a brand promise to match: <strong>Crypto you can count on</strong>. Four brand principles (professional, simple, accessible and helpful) guide every decision, with unique selling points to keep the story consistent.</p>",
                         ["dcx-brand-book.webp", "dcx-purpose.webp"]),
            "personality": ("<p>Drawn from the Sage and Innocent archetypes: knowledgeable and reassuring, but open, optimistic and free of jargon.</p>", []),
            "voice": ("<p>Friendly, genuine and experienced — a mentor rather than a faceless corporation. The voice comes with writing rules, a glossary of everyday words, a naming structure for sub-brands and social channels, and rewritten website and help copy that explains crypto in plain English.</p>", []),
            "visual": ("<p>In a category full of dark, hyper-masculine brands, dcx is a breath of fresh air. Soft, beachy colours — Sun, Sunset, Sky and Sea — feel bright, clean and optimistic. The shapes of the logo become a flexible set of brand devices, supported by Plus Jakarta Sans, warm and natural photography and a custom icon set.</p>",
                       ["dcx-colours.webp", "dcx-brand-devices.webp", "dcx-typography.webp", "dcx-photography.webp", "dcx-iconography.webp", "dcx-digital.webp"]),
            "logo": ("<p>The stylised wings of the x represent the brand’s freedom-loving purpose, in the four colours of the palette.</p>", ["dcx-logo.webp"]),
        },
        "use": {
            "digital": ["dcx-web-full.webp", "dcx-app-trading.webp", "dcx-app-onboarding.webp", "dcx-coach-full.webp", "dcx-prime-full.webp"],
            "documents": ["dcx-magazine-03.webp", "dcx-magazine.webp"],
            "merchandise": ["dcx-brand-in-use.webp"],
        },
        "result": """<p>A complete brand — strategy, personality, tone of voice, identity and visual language — plus a consumer website, app and the dcx prime institutional platform, ready for launch. dcx is launching soon.</p>""",
    },

    "applied-ev-case-study": {
        "sector": "Autonomous vehicle technology",
        "year": "2022",
        "did": ["Brand strategy", "Personality", "Tone of voice", "Naming", "Website"],
        "challenge": """<p>Based in Melbourne, Applied EV had spent six years reimagining commercial transport — developing the software and control systems that let vehicles run on code, and building beautifully engineered prototypes to prove it. The team had grown to more than 60 people and was preparing to raise further capital.</p>
<p>To get ready, they wanted to sharpen their brand, starting with whether a new name would better capture who they are and what they do. They also needed clearer messaging, a new website and a system for naming their software and vehicles into the future.</p>""",
        "approach": """<p>We started with research: one-on-one interviews with the leadership team, a review of competitors here and overseas, and a deep dive into the company’s own documents. A brand personality workshop then helped the team agree on who Applied EV is — and who it isn’t. That strategy became the foundation for naming, messaging and the website.</p>""",
        "brand": {
            "strategy": ("<p>Five brand principles to guide every decision. Is it professional? Is it simple? Is it fit for the future? Is it universal? Is it elegant?</p>",
                         ["aev-brand-deck.webp", "aev-principles.webp"]),
            "personality": ("<p>Young and fresh, yet credible and professional — Silicon Valley cool with New York style and a Melbourne heart.</p>", []),
            "voice": ("<p>Clear and confident, explaining complex technology in plain language for customers, partners and investors.</p>", []),
            "naming": ("<p>We explored descriptive, associative and invented names over several rounds, testing each shortlisted name on vehicle livery, apps, merchandise and stationery. In the end, the team chose to build on the recognition they’d already earned as Applied EV.</p>",
                       ["aev-naming.webp", "aev-concept-ares.webp", "aev-concept-aeva.webp", "aev-name-family.webp", "aev-finalists.webp", "aev-seira.webp"]),
        },
        "use": {
            "digital": ["aev-web-home.webp", "aev-web-workforce.webp", "aev-web-fleets.webp", "aev-web-solar.webp"],
            "world": ["aev-warehouse.webp", "aev-dhl-heathrow.webp"],
        },
        "result": """<p>A clear brand strategy, a naming system for software and vehicles, and a new website that tells Applied EV’s story to customers, partners and investors.</p>""",
    },

    "athena-case-study": {
        "sector": "Home loans",
        "year": "2019",
        "did": ["Visual identity", "Logo", "Brand guidelines", "Advertising", "Welcome pack", "Merchandise"],
        "challenge": """<p>Athena had a robust brand strategy and a punchy tone of voice by <a href="http://thedefinery.biz/" rel="noopener">The Definery</a>, but its journey to a new visual identity was stop-start. Over 12 months, several design agencies produced concepts that felt too safe, static and conventional for such a provocative strategy.</p>
<p>So Athena threw everything out and started again. Our brief: a new logo and visual language that brought the strategy to life — transformative, bold, human, free-flowing and different.</p>""",
        "approach": """<p>With a fixed launch date, we set up agile, fortnightly sessions with the core executive team so decisions could be made on the spot. We immersed ourselves in Athena’s brand, products and the wider industry to create a detailed visual audit, wrote a simple set of design principles from the existing strategy, then developed conceptual prototypes across digital, stationery and advertising. Finally, we captured everything in rules and guidelines for Athena and its partners.</p>""",
        "brand": {
            "strategy": ("<p>The strategy by The Definery positioned Athena as the game-changing goddess of good stuff: a lender that wants you to pay off your home loan faster. Our design principles translated it into a visual brief.</p>", []),
            "personality": ("<p>Fierce yet friendly. Modern, bold and full of human energy. Dynamic and different. Fearless with feeling.</p>", []),
            "voice": ("<p>Punchy and provocative — “Love us and leave us” — and the identity was built to shout it, from a bus wrapped in chains to street posters that tell you to free yourself from mortgage bondage.</p>", []),
            "visual": ("<p>A dynamic colour palette, sharp angles and layered shapes taken from the logo create drama in any space, from a LinkedIn tile to a bus wrap.</p>", ["athena-logo-01.webp"]),
            "logo": ("<p>A big bold ‘A’ for ‘Awesome’ and the promise of new beginnings. Origami that creates something extraordinary from the ordinary, an arrow pointing to financial freedom, and a hand placed firmly on her heart.</p>", ["athena-logo-02.webp"]),
        },
        "use": {
            "digital": ["athena-digital-web-01.webp", "athena-digital-web-03.webp", "athena-digital-web-03-rx5g2.webp"],
            "social": ["athena-digital-linkedin.webp", "athena-digital-ad-sm.webp", "athena-digital-ad-tower.webp"],
            "advertising": ["athena-bus-wrap-04.webp", "athena-ooh-02.webp", "athena-ooh-15.webp", "athena-ooh-17.webp", "athena-ooh-18.webp", "athena-ooh-19.webp"],
            "documents": ["athena-brand-05a.webp", "athena-brochure-sq-cover.webp", "athena-brochure-sq-inside.webp"],
            "stationery": ["athena-brand-stationery.webp"],
            "merchandise": ["athena-t-shirt-02.webp", "team-photo-c3158084.webp", "athena-fast50-tee.webp"],
        },
        "result": """<p>Over an intensive five months, we delivered a new identity and visual language that propelled Athena into the big time. It generated more than $345 million in loan applications within a week of launch. Later that year Athena raised $70 million — then the largest Australian-led venture capital round — and in May 2021 broke its own record with a further $90 million.</p>""",
        "recognition": [
            "2020 Canstar Innovation Excellence Award, Investment Variable Home Lender of the Year",
            "2020 Mozo Experts Choice Awards, Best Home Loan Innovation",
            "2020 Finnies, Emerging FinTech Organisation of the Year and Excellence in Consumer Lending",
            "2020 Australian FinTech Awards, Best Bank and Non-Bank Collaboration",
            "2020 RateCity Awards, Best New Home Loan, Best Variable Home Loan and Best Investment Variable Home Loan",
            "2021 Canstar, Investment Variable Home Lender of the Year",
            "2021 Mozo Experts Choice Awards, Best Home Loan Innovation",
            "2021 AFR BOSS Most Innovative Companies, Banking, Superannuation and Financial Services",
            "2021 Finnies, FinTech Organisation of the Year, Excellence in Consumer Lending and Female Fintech Leader of the Year",
            "2021 RateCity Awards, Best Refinance Home Loan",
        ],
        "quotes": [("Rob has been amazing and we’re thrilled with the outcome. We can’t wait to launch the new brand!", "Esse Turnbull", "Experience Director, Athena")],
    },

    "cover-genius-case-study": {
        "sector": "Insurance technology",
        "year": "2019",
        "did": ["Brand strategy", "Personality", "Tone of voice", "Visual identity", "Logo suite", "Brand guidelines", "Training"],
        "challenge": """<p>Despite rapid growth, Cover Genius had devoted little time to its brand since launching in 2014. Its tone and look were applied inconsistently across markets, its messaging didn’t capture everything it did well, and ambitious plans for new products made the problem harder.</p>
<p>The brief: define a new brand strategy, then use it to create a tone of voice and visual identity that would unite Cover Genius’ products and work across all 60 of its international markets.</p>""",
        "approach": """<p>We worked in six steps. We <strong>confirmed</strong> the brief, process and timings. We <strong>consumed</strong> everything about the business, its plans and its competitors through interviews and workshops. We <strong>created</strong> the brand strategy, then turned it into <strong>concepts</strong> across key media. We <strong>clarified</strong> everything in detailed guidelines, and <strong>coached</strong> teams in Australia and overseas to bed in the new brand.</p>""",
        "brand": {
            "strategy": ("<p>A detailed articulation of everything Cover Genius stands for — purpose, principles, manifesto and a messaging matrix — so the company can tell its story consistently across every market.</p>", []),
            "personality": ("<p>Smart, restless and forward-focused, with a sense of spirit, innovation and energy.</p>", []),
            "voice": ("<p>A simple, consistent set of messages that lets Cover Genius explain what it does — and why it matters — in every market.</p>", []),
            "visual": ("<p>As a nod to the previous brand colour, we stripped out the magenta to create a fresh new palette led by yellow, with angled lines and a new illustration style.</p>",
                       ["cover-genius-brand-04a.webp", "cover-genius-illo-01.webp"]),
            "logo": ("<p>The brief was a whole collection of brands that each work on their own, yet are unmistakably together. So we built a suite of logos from the same brightly coloured building blocks. In the Cover Genius logo, the ‘C’ protects the ‘G’, and the chevrons always point upwards. The same shapes, type and angles create RentalCover.com and XCover.com, each with a character of its own but clearly part of the family.</p>",
                     ["cover-genius-logo-01.webp", "cover-genius-logo-03.webp", "cover-genius-logo-02.webp", "cover-genius-brand-08.webp", "cover-genius-brand-10.webp"]),
        },
        "use": {
            "digital": ["cover-genius-web-01.webp", "cover-genius-web-03.webp", "cover-genius-web-02.webp"],
            "advertising": ["cover-genius-brochure-04.webp"],
            "documents": ["cover-genius-brochure-08.webp", "cover-genius-brand-01.webp"],
            "signage": ["cover-genius-brand-07.webp"],
            "merchandise": ["cover-genius-tee-02.webp"],
            "world": ["cover-genius-nyse-02.webp", "cover-genius-nasdaq.webp"],
        },
        "result": """<p>In six months, we delivered an all-encompassing brand strategy and revamped how Cover Genius and its products look and sound. A few months after launch, Cover Genius signed eBay and Skyscanner, and in late 2021 added Amazon and Ryanair. By September 2021 it was valued at A$1 billion.</p>""",
        "recognition": [
            "2019 Insurance, technology and retail industry awards in the US, UK, EU, South East Asia and Australia",
            "2020 Ranked #1 in the Financial Times list of the fastest-growing companies in Asia-Pacific",
        ],
        "quotes": [("We engaged M | Academy to assist us with a company-wide brand and visual identity refresh. Rob’s understanding of branding, and his ability to extract our DNA, Vision and Purpose from multiple stakeholders (including our founders) was first class. He then worked with our marketing and design functions to translate that into our newly refreshed visual identity. We couldn’t have been happier with the process and outcome that was provided by M | Academy.", "Luke Targett", "Head of Marketing, Cover Genius")],
    },

    "codafication": {
        "sector": "Property claims software",
        "year": "2020",
        "did": ["Brand strategy", "Naming strategy", "Go-to-market strategy", "Tone of voice", "Visual identity", "Logo", "Style guides"],
        "challenge": """<p>Codafication’s products had the capacity to revolutionise how data is captured, yet confidentiality clauses with clients and an inability to tell their story simply were holding them back.</p>
<p>The brief: articulate who Codafication is, set a clear go-to-market strategy, and create a name, identity, tone of voice and style guide for its new product, Crunchwork.</p>""",
        "approach": """<p>We flew to Codafication’s Brisbane head office for an intensive branding workshop with the leadership team to unlock their purpose, then immersed ourselves in their business, competitors and industry. As the pandemic hit, we kept going over Zoom twice a week.</p>""",
        "brand": {
            "strategy": ("<p>A comprehensive brand strategy book, naming strategy and go-to-market strategy that gave Codafication and Crunchwork a clear story to tell.</p>", []),
            "personality": ("<p>Hard-working and easy-going: Crunchwork is the virtual office manager that takes the crunch out of the job.</p>", []),
            "voice": ("<p>Friendly, plain-spoken and practical, written for the tradespeople and claims teams who use it every day.</p>", []),
            "visual": ("<p>A bright colour scheme and bold, rounded shapes that bed in the easy-going nature of the brand, documented in comprehensive style guides.</p>", []),
            "logo": ("<p>A new identity for Crunchwork, Codafication’s hard-working virtual office manager.</p>", ["cw-brand-14.webp"]),
        },
        "use": {
            "digital": ["screen-shot-2021-04-21-at-1-23-12-pm.webp", "cw-brand-10.webp"],
            "documents": ["cw-brand-06.webp", "cw-brand-01.webp"],
            "stationery": ["cw-brand-15.webp"],
            "merchandise": ["cw-brand-13.webp"],
            "world": ["crunchworklaunch-104-1536x1025.webp"],
        },
        "result": """<p>A huge program of work, delivered over Zoom: a brand strategy book, naming and go-to-market strategies, and a tone of voice and visual identity that stretch across all of Codafication’s brands, including Crunchwork.</p>""",
        "quotes": [("It was an awesome experience working with Rob. I really got a lot from it, and I’m sure there is more we can do in the future together.", "Daniel Sandaver", "Managing Director, Codafication"),
                   ("It all looks amazing.", "Dominique Tuck", "Customer Success Officer, Codafication")],
    },

    "hudson-case-study": {
        "sector": "Recruitment",
        "year": "2016",
        "did": ["Positioning and tagline", "Tone of voice", "Visual identity", "Brand device", "Templates", "Website", "Signage", "Brand guidelines"],
        "challenge": """<p>Hudson’s brand was looking tired and old-fashioned. Marketing was created ad hoc with little consistency between divisions and markets, the business had slipped from first to third in Australia, and the tagline ‘From great people to great performance’ felt empty. Graphically, Hudson was using more than 100 dark, muddy colours that reproduced poorly — just as over 80% of its communications moved to digital.</p>
<p>The brief: take a digital-first approach to create a consistent, coherent brand that is simple to manage, relevant to every division and market, and feels modern and fresh.</p>""",
        "approach": """<p>Meeting twice a week, we worked hand-in-hand with Hudson’s local and global marketing teams. We audited Hudson’s and its competitors’ marketing, ran workshops with the executive team to map out brand principles, then created prototypes of every element of the new toolkit. We packaged it all in brand guidelines, onboarded internal teams and agencies, and co-signed all marketing during the rollout.</p>""",
        "brand": {
            "strategy": ("<p>A sharper positioning and a new tagline, displayed under the logo, that also became the guiding idea for the entire rebrand.</p>", ["hudson-logo-02.webp"]),
            "personality": ("<p>Modern, fresh and confident — built around Hudson’s commitment to empowering people.</p>", []),
            "voice": ("<p>A new tone of voice that turned ‘From great people to great performance’ from an empty line into a promise the whole business could get behind.</p>", []),
            "visual": ("<p>A hexagonal brand device that houses the logo and lays out complex information, an isometric illustration style, a super-close-up photographic style and a global photo library — replacing more than 100 colours with a simple, digital-ready palette.</p>",
                       ["hudson-signage-03.webp", "hudson-illo-02.webp", "hudson-illo-03.webp", "hudson-book-01.webp", "hudson-book-02.webp"]),
            "logo": ("<p>A new way to view the Hudson logo, sitting on the brand device for a strong, recognisable shape across every communication.</p>", []),
        },
        "use": {
            "digital": ["hudson-digital-web-01.webp", "hudson-digital-web-03.webp", "hudson-mobile-01.webp", "hudson-digital-mobile-02.webp", "hudson-digital-newsletter.webp", "hudson-digital-email.webp"],
            "presentations": ["hudson-preso-01.webp", "hudson-preso-02.webp"],
            "documents": ["hudson-brochure-01.webp", "hudson-brochure-03.webp", "hudson-brand-01.webp", "hudson-brand-03.webp"],
            "stationery": ["hudson-stationery-01.webp"],
            "signage": ["hudson-signage-05.webp", "hudson-signage-04.webp"],
        },
        "result": """<p>Over eight months, we delivered a new brand direction for Hudson that launched internationally across 23 countries.</p>""",
        "quotes": [("We were delighted to work with Rob. Not only was his work excellent, he was a pleasure to work with — consultative, creative, responsive, timely and strategic.", "Katy Knowles", "Chief Marketing Officer, APAC, Hudson")],
    },

    "alpha-indigo-case-study": {
        "sector": "Artificial intelligence",
        "year": "2019",
        "did": ["Brand framework", "Personality", "Tone of voice", "Visual identity", "Logo", "Brand book"],
        "challenge": """<p>Alpha Indigo had recently changed its name to better position itself in the industry. To bed in the name, it wanted to rethink everything about its brand.</p>
<p>The brief: quickly define a brand framework, then create a tone of voice and visual identity for its collateral and a new website — one that positions Alpha Indigo as big enough to attract and service enterprise clients.</p>""",
        "approach": """<p>With a tight budget, we condensed the work. A workshop with the founder and CEO defined the brand personality using archetypes, which gave us the building blocks for how Alpha Indigo looks and sounds. We then built prototypes across key media and captured everything in a brand book.</p>""",
        "brand": {
            "strategy": ("<p>A brand framework built on the tension at the heart of artificial intelligence — the masculine and the feminine, the manufactured and the human.</p>", []),
            "personality": ("<p>Explorers who love freedom: bold, curious and full of dynamic energy.</p>", []),
            "voice": ("<p>Confident and evocative, making a complex subject feel exciting rather than intimidating.</p>", []),
            "visual": ("<p>A push-pull visual language built on the binarisms of AI. Three hero colours — pink, blue and indigo — combine into one striking look, carried into photography that pairs opposing colours.</p>",
                       ["ai-brand-05-7m0lt.webp", "ai-brand-04.webp", "ai-brand-01.webp"]),
            "logo": ("<p>A three-toned angular ‘A’, slightly discordant yet full of dynamic energy.</p>", ["ai-brand-03.webp"]),
        },
        "use": {
            "digital": ["ai-web-01.webp"],
            "documents": ["ai-brand-02.webp"],
        },
        "result": """<p>In just over a month, we delivered a new logo and visual language, laying down the platform for Alpha Indigo to hit the big time.</p>""",
    },

    "otivo-case-study": {
        "sector": "Financial advice",
        "year": "2021",
        "did": ["Brand strategy", "Naming", "Personality", "Tone of voice", "Visual identity", "Logo", "Illustration and icons", "Website and product"],
        "challenge": """<p>Otivo, formerly Map My Plan, had all the ingredients for success — a unique, innovative product and a terrific team. But a dated name, overly complex communication and a less-than-polished look were holding it back.</p>
<p>The brief: a new brand strategy, name, visual identity, tone of voice, website and a simpler way of talking about the product.</p>""",
        "approach": """<p>We began with workshops with the CEO and CTO to uncover the brand purpose. That became our north star for the strategic work that repositioned Otivo as a friendly, trusted alternative to traditional face-to-face advice — and led, beyond the original scope, to a new name.</p>""",
        "brand": {
            "strategy": ("<p>A brand purpose that repositions Otivo as a friendly and trusted alternative to traditional face-to-face advice, summed up in the line <strong>Be better off</strong>.</p>", []),
            "personality": ("<p>Friendly, trusted and professional — finance without the stuffiness.</p>", []),
            "voice": ("<p>A fresh, simple tone that makes financial advice feel personal and welcoming, with a new way of talking about the product.</p>", []),
            "visual": ("<p>Two strong, dynamic colours with a limited supporting palette, and a bespoke visual language — hundreds of hand-drawn icons, illustrations and infographics instead of stock imagery.</p>",
                       ["visual-language.webp", "icons-01.webp", "illustrations-01.webp"]),
            "naming": ("<p>Inspired by the Latin words for ‘choose’ and ‘life’, we helped the team discover a new name.</p>", []),
            "logo": ("<p>A slick new identity that elevated Otivo into the same league as its prospective clients.</p>", ["otivo-logo-h-rgb-k.webp"]),
        },
        "use": {
            "digital": ["otivo-web-full.webp", "otivo-dashboard-full.webp", "otivo-app-onboarding.webp", "otivo-app-home-budget.webp"],
            "documents": ["otivo-brochure-outside.webp", "otivo-brochure-inside.webp", "visual-language-02.webp"],
            "signage": ["otivo-trade-show.webp"],
            "merchandise": ["ot-packaging.webp"],
        },
        "result": """<p>In twelve months, we delivered a new brand strategy, identity, tone of voice and visual language, stationery, templates, advertising, and mobile-optimised websites and apps. The result: an 833% increase in users and more than 400% growth in revenue.</p>""",
        "recognition": [
            "Winner: 2026 Australian Wealth Management Awards, Innovator of the Year – Digital Advice",
            "Winner: 2026 Super Review Super Fund of the Year Awards, Innovator of the Year – Digital Advice",
            "Winner: 2026 Finnies, Most Innovative Fintech Product or Service",
            "Winner: 2026 Finnies, Most Innovative Application of AI in Finance",
            "Winner: 2026 Finder Awards, Fintech Innovation",
            "Winner: 2026 Australian AI Awards, AI Innovator – Financial Services",
            "Finalist: 2026 AFR AI Innovation Awards",
            "Finalist: 2026 ifa Excellence Awards, Digital Advice Strategy of the Year",
            "Finalist: 2026 ifa Excellence Awards, Innovator of the Year – Company",
            "Finalist: 2026 Australian Wealth Management Awards, Executive of the Year – Digital Advice (Paul Feeney)",
            "Winner: 2022 ifa Digital Advice Strategy of the Year",
            "Finalist: 2022 Finder Awards, Innovator of the Year",
            "Finalist: 2022 ifa Transformation of the Year",
            "Finalist: 2022 ifa Innovator of the Year",
        ],
    },

    "task-case-study": {
        "sector": "Out-of-school-hours care",
        "year": "2019",
        "did": ["Brand framework", "Tone of voice", "Visual identity", "Logo", "Website", "Templates"],
        "challenge": """<p>After rapid growth, The After School Klub (TASK) hadn’t invested in its brand. Despite priding itself on doing things differently, TASK looked and sounded dated and inconsistent, and its website wasn’t built for mobile or easy to navigate.</p>
<p>The brief: define a brand framework, create a tone of voice and visual identity, then use them to write and design a new website and key marketing templates.</p>""",
        "approach": """<p>Workshops with TASK’s management team defined the brand strategy and unique selling points. We built prototypes of how the brand would look and sound, chose a CMS the team could manage themselves, mapped wireframes and the content plan, designed the site, rewrote every page for the brand and search, and trained the team to publish it.</p>""",
        "brand": {
            "strategy": ("<p>A brand framework and clear unique selling points for a care provider that does things differently.</p>", []),
            "personality": ("<p>Fun, energetic and caring — a place kids want to go and parents trust.</p>", []),
            "voice": ("<p>Warm, playful and straightforward, rewritten across the entire website to make key information and forms easy to find.</p>", []),
            "visual": ("<p>Bright green and yellow, bold condensed type and playful character illustrations.</p>", []),
            "logo": ("<p>A bold, condensed wordmark that works on vans, windows and screens.</p>", []),
        },
        "use": {
            "digital": ["task-web-full.webp"],
            "signage": ["task-signage-01.webp", "task-window-02.webp"],
        },
        "result": """<p>An all-encompassing new brand and website, laying the foundations for TASK to keep growing.</p>""",
    },
}
