"""Loaders Studios v2 pages: the film home, Studio, Apps, Quizenshi, News and Contact.
Called from build.py. Every page shares one header, one footer, assets/v2.css and assets/v2.js."""
import os, html
from stores import badges

PLAY_QUIZENSHI = "https://play.google.com/store/apps/details?id=com.quizenshi.app"
PLAY_HOMEHUM = "https://play.google.com/store/apps/details?id=com.loadersstudios.sleepsounds"
CH = "https://find-and-update.company-information.service.gov.uk/company/17225067"

NAV = [("/studio/", "Studio"), ("/apps/", "Apps"), ("/for-business/", "For business"), ("/news/", "News"), ("/contact/", "Contact")]


VER = lambda rel: rel


def page2(build_out, relink, path, title, description, body, current="", header="fade"):
    def links():
        return "".join(
            f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>' for h, t in NAV)
    home = path == "index.html"
    script = VER('/assets/v2.js')
    extra = ""
    film_attr = ""
    if home:
        film_attr = f' data-film-src="{script}"'
        extra = f"""
<link rel="canonical" href="https://loadersstudios.com/">
<link rel="preload" as="image" href="/film/c12/f001.webp" fetchpriority="high">
<link rel="stylesheet" href="{VER('/assets/home.css')}">"""
        script = VER('/assets/home.js')
    doc = f"""<!doctype html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="theme-color" content="#07081C">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Loaders Studios">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="https://loadersstudios.com/{path.replace('index.html', '')}">
<meta property="og:image" content="https://loadersstudios.com/assets/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Loaders Studios: a London street at dawn, with the Load Bar logo">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/unbounded-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{VER('/assets/v2.css')}">{extra}
</head>
<body{' class="home"' if home else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="top{' always' if header == 'solid' else ''}">
<div class="wrap">
<a class="brand" href="/" aria-label="Loaders Studios, home"><span class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span>Loaders Studios</a>
<nav aria-label="Main">
<ul class="nav nav-wide">{links()}</ul>
<details class="menu"><summary>Menu</summary><ul class="nav">{links()}</ul></details>
</nav>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
<div class="wrap">
<div><h2>Say hello.</h2><ul><li><a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a></li><li><a href="/privacy/">Website privacy</a></li></ul></div>
<small>Loaders Studios Ltd, registered in England and Wales, company number 17225067. Registered office: 27 Old Gloucester Street, London, WC1N 3AX (<a href="{CH}">Companies House</a>).</small>
</div>
</footer>
<script src="{script}"{film_attr}></script>
</body>
</html>
"""
    doc = relink(doc, path)
    full = os.path.join(build_out, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(doc)


# ---------- the apps, one door each ----------
MABU_ALT = {"globb": "Globb, a red one-eyed Mabu", "nubby": "Nubby, a yellow bunny-eared Mabu", "snoodle": "Snoodle, a green snail Mabu",
            "blorp": "Blorp, a blue jellyfish Mabu", "chuzzo": "Chuzzo, a purple fluffy Mabu"}
MABUS = "".join(f'<img src="/assets/img/v2/mabu-{n}.webp" alt="{a}">' for n, a in MABU_ALT.items())
DOORS = [
    ("d-qz", "/quizenshi/", "App Store and Google Play", "Quizenshi", "Anime quiz battles. Answer fast, hit hard.", "Enter Quizenshi",
     '<img class="art" src="/assets/img/neon-rebellion.webp" alt="" loading="lazy">'),
    ("d-hh", "/sleep-sounds/", "Live on Google Play", "HomeHum", "Real vacuum cleaners, rain, fans and soft noise for sleep. No adverts, ever.", "Enter HomeHum",
     '<div class="pic"><img src="/assets/img/v2/homehum-home.webp" alt="HomeHum\'s home screen, with vacuum cleaner sounds to pick from" loading="lazy"></div>'),
    ("d-dl", "/defectloop/", "App Store and Google Play", "DefectLoop", "Walk the site. Say what you see. A clean snagging report before you leave.", "Enter DefectLoop",
     '<div class="pic"><img src="/assets/img/v2/defectloop-list.webp" alt="DefectLoop\'s list of snags, each with a photo and a status" loading="lazy"></div>'),
    ("d-pl", "https://poundsleft.co.uk", "Web and Google Play", "Pounds Left", "See what is left of your pay, with pension, ISA and mortgage calculators beside it.", "Open Pounds Left",
     '<span class="big" aria-hidden="true">£ left?</span>'),
    ("d-pk", "/life-in-uk/", "Live on the App Store", "Postlark", "Pass the Life in the UK test. Short lessons, and free mock tests to try now.", "Take a free mock test",
     '<div class="pic"><img src="/assets/postlark/05-map.webp" alt="A map lesson in Postlark" loading="lazy"></div>'),
    ("d-mm", "", "Coming soon", "Mabu Mabu", "A fun-facts quiz game for children aged 5 to 10.", "",
     f'<div class="pic">{MABUS}</div>'),
]


STORE_KEY = {"d-qz": "quizenshi", "d-hh": "homehum", "d-dl": "defectloop", "d-pl": "poundsleft", "d-pk": "postlark"}


def door(c, href, tag, name, line, go, pic):
    inner = f'{pic}<span class="tag">{tag}</span><h3>{name}</h3><p>{line}</p>' + (f'<span class="go">{go}</span>' if go else "")
    if href:
        card = f'<a class="door {c}" href="{href}">{inner}</a>'
    else:
        card = f'<div class="door {c}">{inner}</div>'
    return f'<div class="door-item">{card}{badges(STORE_KEY.get(c, ""), name)}</div>'


DOORS_HTML = "".join(door(*d) for d in DOORS)

NEWS = [
    ("2026-12-17", "17 Dec 2026", "Postlark is on the App Store", "Our Life in the UK test app is live on iPhone in the UK, with 64 short lessons and timed mock tests. Free to download."),
    ("2026-12-16", "16 Dec 2026", "DefectLoop and Pounds Left are on Google Play", "DefectLoop, our snagging app, is now on Android as well as iPhone. Pounds Left, our take-home pay calculator, is out as an Android app."),
    ("2026-12-15", "15 Dec 2026", "Quizenshi 1.2 on iPhone: The Forgotten Observatory", "A new story chapter to climb, plus the optional Quizenshi Pass."),
    ("2026-12-14", "14 Dec 2026", "DefectLoop is on the App Store", "Our snagging app is live on iPhone in the UK. Free to download, with optional DefectLoop Pro."),
    ("2026-12-11", "11 Dec 2026", "Quizenshi is on the App Store", "Our anime quiz battler is now on iPhone as well as Android."),
    ("2026-12-02", "2 Dec 2026", "HomeHum is out on Google Play", "Our sleep sounds app is live in the UK. Free, with no adverts, ever."),
    ("2026-11-30", "30 Nov 2026", "Pounds Left is live", "Our take-home pay calculator is out at poundsleft.co.uk, with pension, ISA and mortgage calculators beside it."),
    ("2026-11-30", "30 Nov 2026", "The snagging app becomes DefectLoop", "Our site snagging app has its name. Photo, voice and a branded PDF before you leave site."),
    ("2026-11-28", "28 Nov 2026", "Quizenshi is out on Google Play", "Our first game is live in the UK. Free, with no adverts and nothing to buy."),
    ("2026-11-28", "28 Nov 2026", "loadersstudios.com goes live", "The studio has a home, with a page for each app."),
    ("2026-11-27", "27 Nov 2026", "The vacuums sound right", "The first vacuum cleaner sounds for our sleep app passed their first listening test."),
    ("2026-11-27", "27 Nov 2026", "Pounds Left gets its name", "Our take-home pay calculator has a name. Website first, then the app."),
]


def news_list(items):
    return '<ol class="log">' + "".join(
        f'<li class="rv"><time datetime="{d}">{nice}</time><div><h3>{h}</h3><p>{p}</p></div></li>' for d, nice, h, p in items) + "</ol>"


# ---------- home: the film ----------
BEATS = [
    '<h1 class="film-h1">Modern was yesterday<span>.</span></h1><p class="lead">Loaders Studios is an independent studio in England, building apps, games and tools for what comes next.</p>'
    '<div class="actions"><a class="btn" href="#apps">Explore apps</a><a class="btn quiet" href="/studio/">The studio</a></div><p class="hint">Scroll to watch</p>',
    "<h2>The world is getting its next update.</h2>",
    "<h2>For the people who build the real world.</h2>",
    "<h2>Things as they are. Only easier.</h2>",
    "<h2>For the ones who live in other worlds, and learn something on the way.</h2>",
    "<h2>For players who make their own worlds.</h2>",
    "<h2>For small, curious minds.</h2>",
    "<h2>Rest, sorted.</h2>",
    "<h2>Loaders Studios.</h2><p class=\"lead\">Loading what comes next.</p>",
]

# Reuse the catalogue copy and destinations with the matching scene from the film.
SCENES = {"d-qz": 5, "d-hh": 8, "d-dl": 3, "d-pl": 4, "d-mm": 7}
ART = {code: f"/film/s{n}.webp" for code, n in SCENES.items()} | {"d-pk": "/assets/postlark/river.webp"}


def feature(code, href, tag, name, line, _go, _pic):
    element = "a" if href else "article"
    link = f' href="{href}"' if href else ""
    arrow = '<span class="arrow" aria-hidden="true">↗</span>' if href else ""
    return f"""<{element} class="feature"{link}>
<img src="{ART[code]}" width="1280" height="720" loading="lazy" alt="">
<div><span class="label">{tag}</span><h3>{name}</h3><p>{line}</p></div>{arrow}
</{element}>"""


HOME = f"""
<section class="story" id="story" aria-label="Loaders Studios, a short film">
<div class="screen" aria-hidden="true"><img class="opening" src="/film/c12/f001.webp" width="1280" height="720" fetchpriority="high" alt=""><canvas id="cv"></canvas></div>
<div class="beats">{"".join(f'<div class="beat"><div class="wrap"><div class="txt">{b}</div></div></div>' for b in BEATS)}</div>
</section>

<section class="wrap collection" id="apps" aria-labelledby="apps-title" tabindex="-1">
<div class="head"><h2 id="apps-title">Apps &amp; games</h2><a href="/apps/">All apps</a></div>
<div class="features">{"".join(feature(*item) for item in DOORS)}</div>
</section>

<section class="studio-scene">
<img src="/film/s2.webp" alt="" width="1280" height="720" loading="lazy">
<div class="wrap">
<p class="label">The studio</p>
<h2>Made in England.</h2>
<p class="lead">We build games, everyday tools and learning apps for children. Each has its own name, look and home. We use AI to build them and people to check the work.</p>
<div class="actions"><a class="btn" href="/studio/">Meet the studio</a><a class="btn quiet" href="/for-business/">For business</a></div>
</div>
</section>

<section class="wrap updates">
<div class="head"><h2>Studio news</h2><a href="/news/">All news</a></div>
{news_list(NEWS[:3])}
</section>
"""

# ---------- studio ----------
STUDIO = """
<section class="hero">
<img class="bg" src="/film/s9.webp" alt="">
<div class="wrap">
<h1>Building for the next version of the world.</h1>
<p class="lead">Loaders Studios Ltd is an independent studio in England. We make games, everyday apps and tools, and we use the newest tools to do it.</p>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="head"><h2>What we make</h2></div>
<div class="cols">
<div class="rv"><div class="mark"></div><h3>Games</h3><p>Worlds people want to come back to. Quizenshi, our anime quiz battler, is out now on the App Store and Google Play.</p></div>
<div class="rv"><div class="mark"></div><h3>Everyday apps</h3><p>Small apps that do one job really well. HomeHum for sleep and Pounds Left for your pay.</p></div>
<div class="rv"><div class="mark"></div><h3>Tools for work</h3><p>Software for people who work with their hands. DefectLoop turns a walk round site into a report.</p></div>
<div class="rv"><div class="mark"></div><h3>Learning</h3><p>Fun that teaches something. Mabu Mabu, a fun-facts game for children, is on the way.</p></div>
<div class="rv"><div class="mark"></div><h3>Software for businesses</h3><p>Booking systems, branded apps and websites, built to fit how a business already works. <a href="/for-business/">See what we build</a>.</p></div>
</div>
</div>
</section>

<section class="band">
<div class="wrap split">
<img class="rv" src="/film/s4.webp" alt="A village green at golden hour, with an older man on a video call" loading="lazy">
<div class="rv">
<h2>Where we're heading.</h2>
<p class="lead">A family of apps that each stand on their own, with their own name, look and home on the web. Technology that fits into people's lives, from a London commute to a village green, without asking them to change who they are.</p>
</div>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="head"><h2>How we build</h2></div>
<div class="cards">
<div class="card rv"><h3>Fair to use</h3><p>Free to start, clear prices and easy to cancel. Never a paywall at the door.</p></div>
<div class="card rv"><h3>Safe for younger players</h3><p>No adverts in apps made for children, and only the data an app really needs.</p></div>
<div class="card rv"><h3>Built with AI, checked by people</h3><p>We use the newest tools to build fast, and a person checks every app before it ships.</p></div>
<div class="card rv"><h3>Made to last</h3><p>Small apps that do one job really well, and keep getting better after launch.</p></div>
</div>
<div class="actions"><a class="btn" href="/apps/">See the apps</a><a class="btn quiet" href="/contact/">Work with us</a></div>
</div>
</section>
"""

# ---------- apps ----------
APPS = f"""
<section class="hero plain">
<div class="wrap">
<h1>Our apps.</h1>
<p class="lead">Each one has its own name, its own look and its own home. Pick a door.</p>
</div>
</section>
<section class="band" style="padding-top:0">
<div class="wrap doors">{DOORS_HTML}</div>
</section>
"""

# ---------- quizenshi ----------
WORLDS = [("shadow-academy", "Shadow Academy", "Shadow Academy: a winding stone staircase up to a gothic castle under a purple moon"),
          ("neon-rebellion", "Neon Rebellion", "Neon Rebellion: a glowing pink and blue staircase up to a neon city"),
          ("spirit-kingdom", "Spirit Kingdom", "Spirit Kingdom: lantern-lit stairs and red gates climbing to a shrine under a red moon")]
QUIZ = f"""
<section class="hero">
<img class="bg" src="/assets/img/neon-rebellion.webp" alt="" style="object-position:50% 30%">
<div class="wrap">
<img src="/assets/img/quizenshi-icon.webp" alt="Quizenshi app icon" width="72" height="72" style="border-radius:18px;margin-bottom:24px">
<h1>Quizenshi</h1>
<p class="lead">Anime quiz battles. Every right answer powers your hero's next attack.</p>
{badges("quizenshi", "Quizenshi")}
<p class="hint">Free to play on iPhone and Android.</p>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="head"><h2>Three worlds. One climb.</h2><p>Fight your way up Shadow Academy, Neon Rebellion and Spirit Kingdom. Each world has its own bosses waiting at the top.</p></div>
<div class="shots">{"".join(f'<figure class="rv" style="margin:0"><img src="/assets/img/{f}.webp" alt="{alt}" loading="lazy"><figcaption class="muted" style="margin-top:12px">{n}</figcaption></figure>' for f, n, alt in WORLDS)}</div>
</div>
</section>

<section class="band">
<div class="wrap split">
<div class="rv"><h2>Answer fast. Hit hard.</h2><p class="lead">Every question is checked twice. Answer right and your hero strikes. Keep the streak going to land a special move.</p></div>
<div class="shots rv" style="grid-template-columns:repeat(2,minmax(0,1fr))"><img src="/assets/img/shot-01-battle.webp" alt="A battle in Quizenshi" loading="lazy"><img src="/assets/img/shot-02-special.webp" alt="A special move in Quizenshi" loading="lazy"></div>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="head"><h2>Questions</h2></div>
<p class="lead" style="margin-top:0">Help with the game: <a href="mailto:support@loadersstudios.com?subject=Quizenshi">support@loadersstudios.com</a>, with Quizenshi in the subject.</p>
<p class="lead">How the game handles your data: <a href="https://quizenshi.com/privacy/">Quizenshi privacy policy</a>. Our site, game rules and help: <a href="https://quizenshi.com/">quizenshi.com</a>.</p>
</div>
</section>
"""

# ---------- for business: bespoke software and websites ----------
BIZ_MAIL = "mailto:hello@loadersstudios.com?subject=Software%20for%20my%20business"

# Case studies. Leave this empty until a client's product is live AND the client has agreed to be named.
# The "Our work" section only appears on the page once there is at least one entry. Each entry:
# {"name": "Client name", "line": "One line on what we built",
#  "body": "Two or three sentences: the problem, what we built, what changed. Real results only.",
#  "img": "/assets/img/v2/<file>.webp", "alt": "What the picture shows", "href": "https://client-site"}
CASE_STUDIES = []


def case_studies():
    if not CASE_STUDIES:
        return ""
    rows = "".join(
        f'''<div class="wrap split case">
<img class="rv" src="{c["img"]}" alt="{html.escape(c["alt"])}" loading="lazy">
<div class="rv"><h3>{html.escape(c["name"])}</h3><p class="lead" style="margin-top:12px">{html.escape(c["line"])}</p><p class="case-body">{html.escape(c["body"])}</p>
<div class="actions"><a class="btn quiet" href="{c["href"]}">Visit {html.escape(c["name"])}</a></div></div>
</div>''' for c in CASE_STUDIES)
    return f'''<section class="band" id="work" aria-labelledby="work-title">
<div class="wrap"><div class="head"><h2 id="work-title">Our work</h2></div></div>
{rows}
</section>'''


BIZ_FAQ = [
    ("How much does it cost?", "It depends on what you need. Branded apps on our platform are a monthly licence, so there is no big bill up front. Tell us about your business and we'll give you a clear price."),
    ("Do you work with small businesses?", "Yes. We build for small teams who need software that fits them, not the other way round."),
    ("What happens after it goes live?", "For apps on our platform, we host them, keep them up to date and fix anything that breaks, as part of the monthly licence."),
    ("Can you build just a website?", "Yes. We build websites on their own, or with booking and payments built in."),
]


def biz():
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in BIZ_FAQ)
    return f'''
<section class="hero">
<img class="bg" src="/film/s3.webp" alt="">
<div class="wrap">
<h1>Software that fits your business.</h1>
<p class="lead">We build booking systems, job management apps and websites for businesses, shaped around how you already work.</p>
<div class="actions"><a class="btn" href="{BIZ_MAIL}">Tell us what you need</a><a class="btn quiet" href="#build">What we build</a></div>
</div>
</section>

<section class="band" id="build" aria-labelledby="build-title">
<div class="wrap">
<div class="head"><h2 id="build-title">What we build</h2></div>
<div class="cols">
<div class="rv"><div class="mark"></div><h3>Booking and jobs</h3><p>Customers book online, jobs go to the right person, and you see the whole day in one place.</p></div>
<div class="rv"><div class="mark"></div><h3>Your own branded app</h3><p>An app with your name and colours, on a platform we run and keep improving.</p></div>
<div class="rv"><div class="mark"></div><h3>Websites</h3><p>Fast, clear sites that win work, with booking built in if you want it.</p></div>
<div class="rv"><div class="mark"></div><h3>Tools for one hard job</h3><p>Software for a task that eats your week. <a href="/defectloop/">DefectLoop</a> turns a walk round site into a report.</p></div>
</div>
</div>
</section>

<section class="band" aria-labelledby="how-title">
<div class="wrap">
<div class="head"><h2 id="how-title">How it works</h2></div>
<div class="cards">
<div class="card rv"><h3>We listen</h3><p>A call about how your business runs today, and where the time goes.</p></div>
<div class="card rv"><h3>We build</h3><p>You see working screens early and often, and tell us what to change.</p></div>
<div class="card rv"><h3>We keep it running</h3><p>We host it, update it and support it, so it never goes stale.</p></div>
</div>
</div>
</section>
{case_studies()}
<section class="band" id="faq" aria-labelledby="faq-title">
<div class="wrap">
<div class="head"><h2 id="faq-title">Questions</h2></div>
<div class="faq">{faq}</div>
<div class="actions"><a class="btn" href="{BIZ_MAIL}">Tell us what you need</a><a class="btn quiet" href="/contact/">Other ways to reach us</a></div>
</div>
</section>
'''


# ---------- news ----------
NEWS_PAGE = f"""
<section class="hero plain">
<div class="wrap"><h1>News.</h1><p class="lead">What the studio has shipped, newest first.</p></div>
</section>
<section class="band" style="padding-top:0"><div class="wrap">{news_list(NEWS)}</div></section>
"""

# ---------- contact ----------
CONTACT = """
<section class="hero plain">
<div class="wrap"><h1>Get in touch.</h1><p class="lead">We read every email and answer as soon as we can.</p></div>
</section>
<section class="band" style="padding-top:0">
<div class="wrap cards">
<div class="card"><h3>Help with an app</h3><p><a href="mailto:support@loadersstudios.com">support@loadersstudios.com</a></p><p>Put the app's name in the subject.</p></div>
<div class="card"><h3>Software or a website for your business</h3><p><a href="mailto:hello@loadersstudios.com?subject=Software%20for%20my%20business">hello@loadersstudios.com</a></p><p>Tell us what your business does and what slows it down. <a href="/for-business/">What we build</a>.</p></div>
<div class="card"><h3>Press, partners and business</h3><p><a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a></p></div>
</div>
</section>
"""


def build(out, relink, ver=None):
    global VER
    if ver: VER = ver
    page2(out, relink, "index.html", "Loaders Studios - building for what comes next",
          "Loaders Studios is an independent studio in England, building apps, games and tools for what comes next. Makers of Quizenshi, HomeHum, DefectLoop, Pounds Left and Postlark.",
          HOME)
    page2(out, relink, "studio/index.html", "The studio - Loaders Studios",
          "Who Loaders Studios is, what we make and where we're heading.", STUDIO, "/studio/")
    page2(out, relink, "apps/index.html", "Our apps - Loaders Studios",
          "Quizenshi, HomeHum, DefectLoop, Pounds Left, Postlark and Mabu Mabu.", APPS, "/apps/", header="solid")
    page2(out, relink, "quizenshi/index.html", "Quizenshi: anime quiz battles - Loaders Studios",
          "Anime quiz battles on the App Store and Google Play. Free to play.", QUIZ, "/apps/")
    page2(out, relink, "for-business/index.html", "Software and websites for your business - Loaders Studios",
          "Loaders Studios builds booking systems, job management apps, branded apps and websites for businesses.", biz(), "/for-business/")
    page2(out, relink, "news/index.html", "News - Loaders Studios",
          "What Loaders Studios has shipped, newest first.", NEWS_PAGE, "/news/", header="solid")
    page2(out, relink, "contact/index.html", "Contact - Loaders Studios",
          "Email Loaders Studios for help with an app, press or business.", CONTACT, "/contact/", header="solid")
