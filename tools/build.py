"""Builds the static loadersstudios.com site into ../site. Run: python3 build.py"""
import os, html
import re, sys
PREVIEW = "--preview" in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_preview" if PREVIEW else "")

def relink(doc, path):
    """Preview build: turn root links into relative ones that end in index.html."""
    if not PREVIEW:
        return doc
    prefix = "../" * path.count("/")
    def fix(m):
        attr, target = m.group(1), m.group(2)
        frag = ""
        if "#" in target:
            target, frag = target.split("#", 1); frag = "#" + frag
        target = target.lstrip("/")
        if target == "" or target.endswith("/"):
            target += "index.html"
        return f'{attr}="{prefix}{target}{frag}"'
    return re.sub(r'(href|src)="(/[^"]*)"', fix, doc)
PLAY_QUIZENSHI = "https://play.google.com/store/apps/details?id=com.quizenshi.app"
CH = "https://find-and-update.company-information.service.gov.uk/company/17225067"

def page(path, title, description, body, theme=""):
    links = """<li><a href="/#apps">Our apps</a></li>
    <li><a href="/#log">Studio log</a></li>
    <li><a href="/#contact">Contact</a></li>"""
    nav = f"""
<ul class="nav-list nav-wide">{links}</ul>
<details class="menu">
  <summary>Menu</summary>
  <ul class="nav-list">{links}</ul>
</details>"""
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/onest-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body class="{theme}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
<div class="container">
<a class="brand" href="/"><span class="loadbar-mark" aria-hidden="true"><span></span><span></span><span></span><span></span></span>Loaders Studios</a>
<nav aria-label="Main">{nav}</nav>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
<div class="container">
<p>Loaders Studios Ltd, registered in England and Wales, company number 17225067. <a href="{CH}">Registered office on Companies House</a></p>
<ul>
<li><a href="/privacy/">Website privacy</a></li>
<li><a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a></li>
</ul>
</div>
</footer>
<script src="/assets/menu.js" defer></script>
</body>
</html>
"""
    doc = relink(doc, path)
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(doc)

STAGES = ["Idea", "Planning", "Building", "Testing", "In review", "Live"]

def board_row(name, href, tile, line, done, status_html):
    bars = "".join(f'<span class="stage{" done" if i < done else ""}"></span>' for i in range(6))
    name_html = f'<a href="{href}">{name}</a>' if href else name
    return f"""<li class="app-row">
<div class="app-name"><span class="app-tile {tile}" aria-hidden="true"></span><div><h3>{name_html}</h3><p>{line}</p></div></div>
<div><div class="stages" role="img" aria-label="{name}: stage {done} of 6, {STAGES[done-1]}">{bars}</div><div class="stage-labels" aria-hidden="true">{"".join(f"<span>{s}</span>" for s in STAGES)}</div></div>
<p class="app-status">{status_html}</p>
</li>"""

home = f"""
<section class="hero container">
<h1>Small apps that do one thing <span class="highlight">really well.</span></h1>
<p class="lead">Games, calm sounds and handy tools from a family-run studio in England.</p>
<div class="actions"><a class="button" href="#apps">See our apps</a><a class="button button-quiet" href="#contact">Get in touch</a></div>
</section>

<section class="section container" id="apps" aria-labelledby="apps-title">
<div class="section-head"><h2 id="apps-title">What we're making</h2><p>Updated <time datetime="2026-11-28">28 November 2026</time></p></div>
<ul class="board">
{board_row("Quizenshi", "https://quizenshi.com", "tile-quizenshi", "Anime quiz battles", 6, f'<a href="{PLAY_QUIZENSHI}">Live on Google Play</a>')}
{board_row("Sleep sounds", "/sleep-sounds/", "tile-sleep", "Calm and vacuum sounds for sleep", 3, '<a href="/sleep-sounds/">Coming in December</a>')}
{board_row("Pounds Left", "", "tile-pounds", "UK take-home pay calculator", 3, "Building")}
{board_row("Site snagging app", "", "tile-site", "Snagging reports for builders", 3, "Building")}
</ul>
</section>

<section class="section container" id="log" aria-labelledby="log-title">
<div class="section-head"><h2 id="log-title">Studio log</h2></div>
<ol class="log">
<li><time datetime="2026-11-28">28 Nov 2026</time><div><h3>Quizenshi is out on Google Play</h3><p>Our first game is live in the UK. Free, with no adverts and nothing to buy.</p></div></li>
<li><time datetime="2026-11-27">27 Nov 2026</time><div><h3>The vacuums sound right</h3><p>The first vacuum cleaner sounds for our sleep app passed the test at home.</p></div></li>
<li><time datetime="2026-11-27">27 Nov 2026</time><div><h3>Pounds Left gets its name</h3><p>Our take-home pay calculator has a name. Website first, then the app.</p></div></li>
<li><time datetime="2026-11-23">23 Nov 2026</time><div><h3>quizenshi.com goes live</h3><p>Quizenshi has its own website, with its privacy policy and terms.</p></div></li>
</ol>
</section>

<section class="section container" aria-labelledby="family-title">
<div class="band">
<div><h2 id="family-title">The Loader family's studio</h2><p style="margin-top:16px">Named after our family. Every app is tested at home first.</p></div>
<ul><li>Free to start, never a paywall at the door</li><li>Clear prices and easy to cancel</li><li>No adverts in apps for children</li></ul>
</div>
</section>

<section class="section container" id="contact" aria-labelledby="contact-title">
<div class="section-head"><h2 id="contact-title">Get in touch</h2></div>
<div class="contact">
<div><h3>Help with an app</h3><p><a href="mailto:support@loadersstudios.com">support@loadersstudios.com</a></p></div>
<div><h3>Everything else</h3><p><a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a></p></div>
</div>
</section>
"""
page("index.html", "Loaders Studios - small apps that do one thing really well",
     "Loaders Studios is a family-run app studio in England making games, calm sounds and handy tools.", home)

sleep = """
<section class="app-hero container">
<div>
<h1>Sleep sounds</h1>
<p class="lead" style="margin-top:24px;font-size:1.2rem;color:var(--text-soft);max-width:44ch">Real vacuum cleaners, white, pink and brown noise, rain and fans, playing all night with no adverts.</p>
<div class="actions" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:32px"><a class="button" href="#faq">Questions answered</a><a class="button button-quiet" href="mailto:support@loadersstudios.com?subject=Sleep%20sounds">Email us</a></div>
<p style="margin-top:20px;color:var(--text-soft)">Coming to Google Play in December.</p>
</div>
<div class="shot">Screenshot from the app goes here</div>
</section>

<section class="section container" aria-label="What you get">
<div class="features">
<div><h2 style="font-size:1.3rem">16 sounds free for good</h2><p>Four vacuum cleaners, four noise colours, fans, rain, the sea and more. Nothing free is ever taken away.</p></div>
<div><h2 style="font-size:1.3rem">Plays all night</h2><p>No gaps and no clicks when the sound loops. Add a timer and a slow fade if you want one.</p></div>
<div><h2 style="font-size:1.3rem">Nothing to sign up to</h2><p>No account and no adverts. It works with no internet, and your mixes stay on your phone.</p></div>
</div>
</section>

<section class="section container" id="faq" aria-labelledby="faq-title">
<div class="section-head"><h2 id="faq-title">Questions</h2></div>
<div class="faq">
<details><summary>Does it keep playing with the screen off?</summary><p>Yes. It plays until you stop it or the timer ends, with controls on your lock screen.</p></details>
<details><summary>Is it really free?</summary><p>Yes. The 16 free sounds stay free. A membership with extra sounds and bigger mixes comes later, and is optional.</p></details>
<details><summary>Does it need the internet?</summary><p>No. Every sound is in the app, so it works on a plane, in a tent or with the wifi off.</p></details>
<details><summary>How do I get help?</summary><p>Email <a href="mailto:support@loadersstudios.com?subject=Sleep%20sounds">support@loadersstudios.com</a> with the app's name in the subject.</p></details>
</div>
</section>

<section class="section container" aria-labelledby="legal-title">
<div class="section-head"><h2 id="legal-title">Privacy and terms</h2></div>
<p><a href="/sleep-sounds/privacy/">Privacy policy</a> and <a href="/sleep-sounds/terms/">terms of use</a> for the app.</p>
</section>
"""
page("sleep-sounds/index.html", "Sleep sounds - Loaders Studios",
     "Calm sounds for sleep with real vacuum cleaners, white, pink and brown noise, rain and fans. No adverts.", sleep, "theme-sleep")

SLEEP_PRIVACY = """
<article class="legal container">
<h1>Sleep sounds: privacy policy</h1>
<p class="updated">Last updated <time datetime="2026-11-28">28 November 2026</time></p>

<h2>Who we are</h2>
<p>The Sleep sounds app is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). We are registered with the Information Commissioner's Office (registration ZC310438). For anything about your data, email <a href="mailto:support@loadersstudios.com?subject=Sleep%20sounds%20privacy">support@loadersstudios.com</a>.</p>

<h2>The short version</h2>
<ul>
<li>No account, no adverts and no advertising ID.</li>
<li>We do not collect your name, email, contacts, location or recordings.</li>
<li>Your favourites, mixes and settings stay on your phone.</li>
<li>If you tap Start on the welcome screen, the app sends anonymous play stats, described below.</li>
</ul>

<h2>Play stats</h2>
<p>After you tap Start, the app tells us when it is first opened, which sound is started, when a timer is set, when a mix is made, and, once memberships arrive, when the members screen is opened and when someone joins. These counts carry no name, no account and no device or advertising ID.</p>
<p>They are collected by Aptabase on servers in the European Union and kept for up to five years. We use them to see which sounds people play, so we can make the app better. Our lawful basis is our legitimate interest in improving the app.</p>

<h2>Google Play</h2>
<p>Google Play handles downloads and updates under Google's own privacy policy. Google may send us anonymous crash and performance reports, which we use only to fix problems.</p>
<p>When memberships arrive, Google Play takes the payment. We never see your card details; Google gives us an order number so we can help with refunds.</p>

<h2>Emails to us</h2>
<p>If you email us, we use what you send only to answer you. We delete support emails 12 months after the last message.</p>

<h2>Children</h2>
<p>The app is made for adults, including parents settling a baby. It does not ask for any information about children.</p>

<h2>Your rights</h2>
<p>You can ask us what we hold about you, ask us to correct or delete it, or object to how we use it, by emailing <a href="mailto:support@loadersstudios.com?subject=Sleep%20sounds%20privacy">support@loadersstudios.com</a>. Because play stats carry no ID, we usually cannot pick out your own. You can also complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>

<h2>Changes</h2>
<p>If this policy changes, we update it here and change the date at the top.</p>
</article>
"""
page("sleep-sounds/privacy/index.html", "Sleep sounds privacy policy - Loaders Studios",
     "How the Sleep sounds app by Loaders Studios Ltd handles data.", SLEEP_PRIVACY, "theme-sleep")

SLEEP_TERMS = """
<article class="legal container">
<h1>Sleep sounds: terms of use</h1>
<p class="updated">Last updated <time datetime="2026-11-28">28 November 2026</time></p>

<h2>Who we are</h2>
<p>The Sleep sounds app is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). Contact us at <a href="mailto:support@loadersstudios.com?subject=Sleep%20sounds">support@loadersstudios.com</a>.</p>

<h2>Using the app</h2>
<p>The app is free to download and use for your own, non-commercial use. Please do not copy, sell or share the sounds outside the app.</p>

<h2>Sounds, not medicine</h2>
<p>The app plays sounds. It is not a medical device and does not diagnose or treat anything. Keep the volume at a comfortable level, and when using it for a baby, keep the volume low and the phone well away from the cot.</p>

<h2>Memberships</h2>
<p>Memberships are not on sale yet. When they arrive, they are bought and cancelled through Google Play, the price is shown before you pay, and you can ask for a refund within 14 days by emailing us with your Google Play order number. The free sounds stay free.</p>

<h2>Keeping it working</h2>
<p>We work hard to keep the app reliable, but it is provided as it is, and we may change or retire sounds or features. Nothing in these terms affects your legal rights as a consumer.</p>

<h2>The law</h2>
<p>These terms are governed by the law of England and Wales.</p>
</article>
"""
page("sleep-sounds/terms/index.html", "Sleep sounds terms of use - Loaders Studios",
     "Terms of use for the Sleep sounds app by Loaders Studios Ltd.", SLEEP_TERMS, "theme-sleep")

SITE_PRIVACY = """
<article class="legal container">
<h1>Website privacy</h1>
<p class="updated">Last updated <time datetime="2026-11-28">28 November 2026</time></p>
<p style="margin-top:24px">This covers loadersstudios.com only. Each app has its own privacy policy on its own page.</p>

<h2>No cookies, no tracking</h2>
<p>This website sets no cookies and runs no analytics, advertising or tracking. Our fonts are stored on this site, so your browser does not contact Google or anyone else to show them.</p>

<h2>Hosting</h2>
<p>The site is hosted by GitHub Pages. GitHub may record visitors' IP addresses in its server logs to keep its service secure, under GitHub's own privacy statement.</p>

<h2>Emails</h2>
<p>If you email us, we use what you send only to answer you, and delete it 12 months after the last message.</p>

<h2>Who we are</h2>
<p>Loaders Studios Ltd, registered in England and Wales, company number 17225067, ICO registration ZC310438. Email <a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a>. You can complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>
</article>
"""
page("privacy/index.html", "Website privacy - Loaders Studios", "Privacy notice for loadersstudios.com.", SITE_PRIVACY)

NOT_FOUND = """
<section class="hero container">
<h1>This page is still <span class="highlight">loading.</span></h1>
<p class="lead">Or it never existed. Either way, there is nothing here.</p>
<div class="actions"><a class="button" href="/">Back to the home page</a></div>
</section>
"""
page("404.html", "Page not found - Loaders Studios", "Page not found.", NOT_FOUND)
print("built")
