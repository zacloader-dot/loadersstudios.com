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

import hashlib
def ver(rel):
    """Short content hash of an asset, added as ?v= so browsers always fetch the version that matches the page."""
    full = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", rel.lstrip("/"))
    with open(full, "rb") as fh:
        return rel + "?v=" + hashlib.md5(fh.read()).hexdigest()[:8]
PLAY_QUIZENSHI = "https://play.google.com/store/apps/details?id=com.quizenshi.app"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stores import badges
CH = "https://find-and-update.company-information.service.gov.uk/company/17225067"

def page(path, title, description, body, theme="", scroll=False, head_extra=""):
    links = """<li><a href="/studio/">Studio</a></li>
    <li><a href="/apps/">Apps</a></li>
    <li><a href="/news/">News</a></li>
    <li><a href="/contact/">Contact</a></li>"""
    nav = f"""
<ul class="nav-list nav-wide">{links}</ul>
<details class="menu">
  <summary>Menu</summary>
  <ul class="nav-list">{links}</ul>
</details>"""
    scroll_css = f'<link rel="stylesheet" href="{ver('/assets/scroll.css')}">' if scroll else ""
    scroll_js = f'<script src="{ver('/assets/scroll.js')}"></script>' if scroll else ""
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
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
<link rel="preload" href="/assets/fonts/onest-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver('/assets/site.css')}">
{scroll_css}
{head_extra}</head>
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
<p>Loaders Studios Ltd, registered in England and Wales, company number 17225067. Registered office: 27 Old Gloucester Street, London, WC1N 3AX (<a href="{CH}">Companies House</a>).</p>
<ul>
<li><a href="/privacy/">Website privacy</a></li>
<li><a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a></li>
</ul>
</div>
</footer>
<script src="{ver('/assets/menu.js')}" defer></script>
{scroll_js}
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

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "home.html"), encoding="utf-8") as f:
    home = f.read()
# The home page is now the v2 film page (tools/v2.py). The old home stays in home.html for reference.

sleep = f"""
<section class="app-hero container">
<div>
<h1>HomeHum</h1>
<p class="lead" style="margin-top:24px;font-size:1.2rem;color:var(--text-soft);max-width:44ch">Real vacuum cleaners, white, pink and brown noise, rain and fans, playing all night with no adverts.</p>
{badges("homehum", "HomeHum")}
<div class="actions" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:20px"><a class="button button-quiet" href="#faq">Questions answered</a></div>
<p style="margin-top:20px;color:var(--text-soft)">Free on the App Store and Google Play in the UK. No adverts, ever.</p>
</div>
<img class="shot-img" src="/assets/img/v2/homehum-home.webp" alt="HomeHum's home screen, with vacuum cleaner sounds to pick from" width="787" height="1400">
</section>

<section class="section container" aria-labelledby="screens-title">
<div class="section-head"><h2 id="screens-title">Inside the app</h2></div>
<div class="screens"><figure><img src="/assets/img/v2/homehum-home.webp" alt="HomeHum's home screen with vacuum cleaner and noise sounds" width="787" height="1400" loading="lazy"><figcaption>Pick a sound</figcaption></figure><figure><img src="/assets/img/v2/homehum-night.webp" alt="A sound playing with the sleep timer open" width="787" height="1400" loading="lazy"><figcaption>Set a timer, or let it play all night</figcaption></figure></div>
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
<details><summary>Does it keep playing with the screen off?</summary><p>Yes. It plays until you stop it or the timer ends.</p></details>
<details><summary>Is it really free?</summary><p>Yes. The 16 free sounds stay free. HomeHum Plus is optional: 10 more sounds and bigger mixes for £1.99 a month, £12.99 a year or £24.99 once (UK prices). It is on iPhone and Android. See the <a href="/sleep-sounds/terms/">terms</a>.</p></details>
<details><summary>Does it need the internet?</summary><p>No. Every sound is in the app, so it works on a plane, in a tent or with the wifi off.</p></details>
<details><summary>Which vacuum sounds are there?</summary><p>Four, recorded from real machines: a big cylinder vacuum, the same vacuum in use, an old upright, and a vacuum heard from the next room. Each is a long recording blended so it never clicks or jumps.</p></details>
<details><summary>Can I use it near a baby?</summary><p>Many parents do. Put the phone across the room, never in or on the cot, and keep the volume low. The app shows the same tip.</p></details>
<details><summary>What is the difference between white, pink and brown noise?</summary><p>White noise is bright and hissy, pink is softer, and brown is deep and rumbly, a bit like a distant waterfall. Try each for a minute and keep the one you like.</p></details>
<details><summary>How do I get help?</summary><p>Email <a href="mailto:support@loadersstudios.com?subject=HomeHum">support@loadersstudios.com</a> with the app's name in the subject.</p></details>
</div>
</section>

<section class="section container" aria-labelledby="legal-title">
<div class="section-head"><h2 id="legal-title">Privacy and terms</h2></div>
<p><a href="/sleep-sounds/privacy/">Privacy policy</a> and <a href="/sleep-sounds/terms/">terms of use</a> for the app.</p>
</section>
"""
SLEEP_LD = """<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[
{"@type":"MobileApplication","name":"HomeHum: Vacuum & White Noise","operatingSystem":"iOS, Android","applicationCategory":"HealthApplication","url":"https://loadersstudios.com/sleep-sounds/","installUrl":"https://play.google.com/store/apps/details?id=com.loadersstudios.sleepsounds","offers":{"@type":"Offer","price":"0","priceCurrency":"GBP"},"publisher":{"@type":"Organization","name":"Loaders Studios Ltd","url":"https://loadersstudios.com/"}},
{"@type":"FAQPage","mainEntity":[
{"@type":"Question","name":"Does it keep playing with the screen off?","acceptedAnswer":{"@type":"Answer","text":"Yes. It plays until you stop it or the timer ends."}},
{"@type":"Question","name":"Is it really free?","acceptedAnswer":{"@type":"Answer","text":"Yes. The 16 free sounds stay free. HomeHum Plus is optional: 10 more sounds and bigger mixes for £1.99 a month, £12.99 a year or £24.99 once (UK prices). It is on iPhone and Android."}},
{"@type":"Question","name":"Which vacuum sounds are there?","acceptedAnswer":{"@type":"Answer","text":"Four, recorded from real machines: a big cylinder vacuum, the same vacuum in use, an old upright, and a vacuum heard from the next room."}},
{"@type":"Question","name":"Can I use it near a baby?","acceptedAnswer":{"@type":"Answer","text":"Many parents do. Put the phone across the room, never in or on the cot, and keep the volume low."}},
{"@type":"Question","name":"Does it need the internet?","acceptedAnswer":{"@type":"Answer","text":"No. Every sound is in the app, so it works with the wifi off."}}
]}]}
</script>
"""
page("sleep-sounds/index.html", "HomeHum: Vacuum & White Noise - Loaders Studios",
     "Vacuum cleaner sounds, white, pink and brown noise, fans and rain for sleep, playing all night with the screen off. Free, no adverts, no account.", sleep, "theme-sleep", head_extra=SLEEP_LD)

SLEEP_PRIVACY = """
<article class="legal container">
<h1>HomeHum: privacy policy</h1>
<p class="updated">Last updated <time datetime="2026-12-13">13 December 2026</time></p>

<h2>Who we are</h2>
<p>The HomeHum app ("HomeHum: Sleep Sounds") is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). We are registered with the Information Commissioner's Office (registration ZC310438). For anything about your data, email <a href="mailto:support@loadersstudios.com?subject=HomeHum%20privacy">support@loadersstudios.com</a>.</p>

<h2>The short version</h2>
<ul>
<li>No account, no adverts and no advertising ID.</li>
<li>We do not collect your name, email, contacts, location or recordings.</li>
<li>Your favourites, mixes and settings stay on your phone.</li>
<li>If you tap Start on the welcome screen, the app sends anonymous play stats, described below.</li>
</ul>

<h2>Play stats</h2>
<p>After you tap Start, the app tells us when it is opened, which sound or mix is started, when a timer is set, when a second sound is added to a mix, and how long the sound played and whether Stop or the timer ended it. Each count also says how many days ago the app was installed. These counts carry no name, no account and no device or advertising ID. You can turn play stats off at any time in Settings (Share play stats).</p>
<p>They are collected by Aptabase on servers in the European Union and kept for up to five years. We use them to see which sounds people play, so we can make the app better. Our lawful basis is our legitimate interest in improving the app.</p>

<h2>App Store and Google Play</h2>
<p>The App Store and Google Play handle downloads and updates under Apple's and Google's own privacy policies. They may send us anonymous crash and performance reports, which we use only to fix problems.</p>
<h2>Memberships and payments</h2>
<p>Optional memberships are bought through the App Store on iPhone or Google Play on Android, and that store takes the payment. We never see, receive or keep your card or bank details. The store tells us which membership was bought, its order number and whether it is still active, so the app can unlock the members' sounds and we can help you with a refund. We keep that only as long as we need it for those purposes and for our tax records.</p>

<h2>Emails to us</h2>
<p>If you email us, we use what you send only to answer you. We delete support emails 12 months after the last message.</p>

<h2>Children</h2>
<p>The app is made for adults, including parents settling a baby. It does not ask for any information about children.</p>

<h2>Your rights</h2>
<p>You can ask us what we hold about you, ask us to correct or delete it, or object to how we use it, by emailing <a href="mailto:support@loadersstudios.com?subject=HomeHum%20privacy">support@loadersstudios.com</a>. Because play stats carry no ID, we usually cannot pick out your own. You can also complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>

<h2>Changes</h2>
<p>If this policy changes, we update it here and change the date at the top.</p>
</article>
"""
page("sleep-sounds/privacy/index.html", "HomeHum privacy policy - Loaders Studios",
     "How the HomeHum app by Loaders Studios Ltd handles data.", SLEEP_PRIVACY, "theme-sleep")

SLEEP_TERMS = """
<article class="legal container">
<h1>HomeHum: terms of use</h1>
<p class="updated">Last updated <time datetime="2026-12-13">13 December 2026</time></p>

<h2>Who we are</h2>
<p>The HomeHum app ("HomeHum: Sleep Sounds") is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). Contact us at <a href="mailto:support@loadersstudios.com?subject=HomeHum">support@loadersstudios.com</a>.</p>

<h2>Using the app</h2>
<p>The app is free to download and use for your own, non-commercial use. Please do not copy, sell or share the sounds outside the app.</p>

<h2>Sounds, not medicine</h2>
<p>The app plays sounds. It is not a medical device and does not diagnose or treat anything. Keep the volume at a comfortable level, and when using it for a baby, keep the volume low and the phone well away from the cot.</p>

<h2>Memberships</h2>
<p>Memberships are optional. The free sounds stay free. You buy them inside the app, through the App Store or Google Play.</p>
<ul>
<li><strong>Prices:</strong> £1.99 a month, £12.99 a year, or £24.99 once for life (UK prices). The price shown in the App Store or Google Play before you pay is the one that applies.</li>
<li><strong>Paying:</strong> you buy through the App Store or Google Play, which takes the payment from your Apple Account or Google account when you confirm. We never see or keep your card or bank details.</li>
<li><strong>Renewing:</strong> monthly and yearly memberships renew automatically at the end of each period unless you cancel at least 24 hours before it ends. Your account is charged for the next period within the 24 hours before the current one ends. The lifetime membership is a single payment and never renews.</li>
<li><strong>Cancelling on iPhone:</strong> open Settings, tap your name, then Subscriptions, choose HomeHum and tap Cancel Subscription.</li>
<li><strong>Cancelling on Android:</strong> open the Google Play Store app, tap your profile picture, then Payments and subscriptions, then Subscriptions, choose HomeHum and tap Cancel subscription.</li>
<li>Deleting the app does not cancel a membership. After you cancel, you keep the members' sounds until the end of the period you have paid for.</li>
<li><strong>Refunds:</strong> refunds are made by the store you paid, under its own refund policy: Apple at reportaproblem.apple.com, or Google Play from your order history. You can also email us with your order number and we will help.</li>
</ul>

<h2>Keeping it working</h2>
<p>We work hard to keep the app reliable, but it is provided as it is, and we may change or retire sounds or features. Nothing in these terms affects your legal rights as a consumer.</p>

<h2>The law</h2>
<p>These terms are governed by the law of England and Wales.</p>
</article>
"""
page("sleep-sounds/terms/index.html", "HomeHum terms of use - Loaders Studios",
     "Terms of use for the HomeHum app by Loaders Studios Ltd.", SLEEP_TERMS, "theme-sleep")

MABU = """
<section class="hero container">
<h1 class="mabu-logo"><img src="/assets/img/mabu/logo.webp" width="240" height="240" alt="Mabu Mabu"></h1>
<p class="lead">Small, chunky creatures who came a long way to learn about Earth, because it is the most interesting planet there is. Their fun-facts quiz game, with a Picture Quiz for ages 5 to 7 and a Night Quiz for ages 7 to 10, is coming soon.</p>
<div class="actions" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:20px"><a class="button" href="https://mabumabu.co.uk/">Visit the Mabu Mabu website</a></div>
</section>

<section class="section container" aria-labelledby="cast-title">
<div class="section-head"><h2 id="cast-title">Meet the Mabus</h2></div>
<div class="mabu-cast">
<figure><img src="/assets/img/mabu/globb.png" width="512" height="512" alt="Globb, a small chunky creature" loading="lazy"><figcaption><h3 style="font-size:1.2rem">Globb</h3><p class="mabu-topic">Knows about: your amazing body</p><p>Cries when happy. Also when sad. Mostly just cries.</p></figcaption></figure>
<figure><img src="/assets/img/mabu/nubby.png" width="512" height="512" alt="Nubby, a small chunky creature" loading="lazy"><figcaption><h3 style="font-size:1.2rem">Nubby</h3><p class="mabu-topic">Knows about: night and space</p><p>Overheard something at 3am and hasn't slept since.</p></figcaption></figure>
<figure><img src="/assets/img/mabu/snoodle.png" width="512" height="512" alt="Snoodle, a small chunky creature" loading="lazy"><figcaption><h3 style="font-size:1.2rem">Snoodle</h3><p class="mabu-topic">Knows about: nature and minibeasts</p><p>Slow to arrive, impossible to forget.</p></figcaption></figure>
<figure><img src="/assets/img/mabu/blorp.png" width="512" height="512" alt="Blorp, a small chunky creature" loading="lazy"><figcaption><h3 style="font-size:1.2rem">Blorp</h3><p class="mabu-topic">Knows about: oceans and water</p><p>Wobbles when nervous. Wobbles when confident. Just wobbles.</p></figcaption></figure>
<figure><img src="/assets/img/mabu/chuzzo.png" width="512" height="512" alt="Chuzzo, a small chunky creature" loading="lazy"><figcaption><h3 style="font-size:1.2rem">Chuzzo</h3><p class="mabu-topic">Knows about: dinosaurs and fossils</p><p>Looks huggable. Is, in fact, huggable.</p></figcaption></figure>
</div>
</section>

<section class="section container" aria-labelledby="parents-title">
<div class="section-head"><h2 id="parents-title">For grown-ups</h2></div>
<p style="max-width:60ch">Every Mabu shouts "Mabu Mabu!" when they learn something new. It means "Wow, I didn't know that!" The game will have no adverts, ever, no chat, no accounts, and nothing that asks a child for personal details. Nothing in the game asks children to buy anything. Questions? Email <a href="mailto:hello@loadersstudios.com?subject=Mabu%20Mabu">hello@loadersstudios.com</a>.</p>
</section>
"""
page("mabu-mabu/index.html", "Mabu Mabu - coming soon - Loaders Studios",
     "Mabu Mabu: small, chunky creatures who teach children fun facts. A quiz game for ages 5 to 10 is coming soon.", MABU, "theme-mabu")

# Set to False if the stores stop offering 14 days free, then rebuild. Also swap assets/defectloop/film.mp4, whose last card names the trial.
DEFECT_TRIAL = False
DEFECT_PRICE = "£5.99 a month or £39.99 a year" + (", after 14 days free" if DEFECT_TRIAL else "")
DEFECT_NOTE = ("The free days are for new subscribers. Pro then renews until you cancel in the App Store or Google Play. Cancel at least 24 hours before the free days end and you pay nothing."
               if DEFECT_TRIAL else "Pro renews until you cancel in the App Store or Google Play.")
DEFECT_LOGO = "before you start the free days" if DEFECT_TRIAL else "before you subscribe"

DEFECT = f"""
<section class="app-hero container">
<div>
<h1>DefectLoop</h1>
<p class="lead" style="margin-top:24px;font-size:1.2rem;color:var(--text-soft);max-width:44ch">Say the snag, take the photo, and send a finished PDF report before you leave site.</p>
{badges("defectloop", "DefectLoop")}
<div class="actions" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:20px"><a class="button button-quiet" href="#report">See a sample report</a><a class="button button-quiet" href="#price">See the price</a></div>
<p style="margin-top:20px;color:var(--text-soft)">3 reports a month free, on iPhone and Android in the UK.</p>
</div>
<figure class="dl-film"><video controls playsinline preload="none" width="720" height="1280" poster="{ver('/assets/defectloop/poster.webp')}" aria-label="DefectLoop film: a snag spoken into the app, circled on a photo and turned into a PDF report"><source src="{ver('/assets/defectloop/film.mp4')}" type="video/mp4"></video><figcaption>25 seconds, from snag to PDF</figcaption></figure>
</section>

<section class="section container" aria-labelledby="screens-title">
<div class="section-head"><h2 id="screens-title">One screen for each snag</h2></div>
<div class="screens"><figure><img src="{ver('/assets/defectloop/talk.webp')}" alt="The new snag screen filled in from the spoken words: gap around the waste pipe, utility, mastic and sealant, high priority" width="787" height="1521" loading="lazy"><figcaption>Tap the mic and talk. The title, room, trade and priority fill in.</figcaption></figure><figure><img src="{ver('/assets/defectloop/circle.webp')}" alt="A red circle drawn round the gap on a photo of the waste pipe" width="787" height="1521" loading="lazy"><figcaption>Circle it on the photo, so nobody has to guess.</figcaption></figure><figure><img src="{ver('/assets/defectloop/list.webp')}" alt="The list of snags for the plot, each with a photo, room, trade and status" width="787" height="1521" loading="lazy"><figcaption>Do the next room, then tap Make report.</figcaption></figure></div>
</section>

<section class="section container" id="report" aria-labelledby="report-title">
<div class="dl-split">
<div><h2 id="report-title">Read a finished report</h2>
<p>The app made this one: a summary, a table of what each trade has left, every snag with its photos, and a signature at the end. The job and the company are made up.</p>
<a class="button" href="{ver('/assets/defectloop/sample-report.pdf')}">Open the sample report (PDF, 5 pages)</a></div>
<div class="dl-pages"><img src="{ver('/assets/defectloop/page-1.webp')}" alt="Page one of the sample report, with a company logo, a summary and a table of snags by trade" width="760" height="1075" loading="lazy"><img src="{ver('/assets/defectloop/page-2.webp')}" alt="Page two of the sample report, with two snags and their marked-up photos" width="760" height="1075" loading="lazy"></div>
</div>
</section>

<section class="section container" id="price" aria-labelledby="price-title">
<div class="section-head"><h2 id="price-title">What it costs</h2></div>
<table class="dl-price">
<thead><tr><td></td><th scope="col">Free</th><th scope="col">DefectLoop Pro</th></tr></thead>
<tbody>
<tr><th scope="row">Price</th><td>£0</td><td>{DEFECT_PRICE}</td></tr>
<tr><th scope="row">Reports</th><td>3 a month</td><td>Unlimited</td></tr>
<tr><th scope="row">Your logo and signature</th><td>No</td><td>On every report</td></tr>
<tr><th scope="row">"Made with DefectLoop" line</th><td>Yes</td><td>No</td></tr>
</tbody>
</table>
<p class="dl-note">{DEFECT_NOTE}</p>
</section>

<section class="section container" aria-labelledby="who-title">
<div class="section-head"><h2 id="who-title">Who's behind it</h2></div>
<p style="max-width:60ch;color:var(--text-soft);font-size:1.1rem">DefectLoop is made by Loaders Studios, founded by Zac Loader. Zac has spent his career in UK construction, in site management, engineering, project management and design, so DefectLoop is built around how snagging really happens on site.</p>
</section>

<section class="section container" id="faq" aria-labelledby="faq-title">
<div class="section-head"><h2 id="faq-title">Questions</h2></div>
<div class="faq">
<details><summary>Do I need an account?</summary><p>No. Open the app and start a project. Nothing to sign up to.</p></details>
<details><summary>Can I see my logo on a report before I pay?</summary><p>Yes. Add your logo and the app shows it on a report {DEFECT_LOGO}.</p></details>
<details><summary>Is what I say sent anywhere?</summary><p>No. Your phone turns your words into text itself. Some older phones cannot do this, and on those you can type instead.</p></details>
<details><summary>Where are my reports kept?</summary><p>On your phone, and nowhere else. A report leaves the phone only when you share it. Deleting the app deletes what is in it, so share the reports you need to keep first.</p></details>
<details><summary>Does it work with no signal?</summary><p>Yes. Taking photos, sorting your words and making the PDF all happen on the phone.</p></details>
<details><summary>Does it tell me whether work meets the regulations?</summary><p>No. It records what you saw and said. Judging the work is your job.</p></details>
<details><summary>How do I get help?</summary><p>Email <a href="mailto:support@loadersstudios.com?subject=DefectLoop">support@loadersstudios.com</a> with the app's name in the subject.</p></details>
</div>
</section>

<section class="section container" aria-labelledby="legal-title">
<div class="section-head"><h2 id="legal-title">Privacy and terms</h2></div>
<p><a href="/defectloop/privacy/">Privacy policy</a> and <a href="/defectloop/terms/">terms of use</a> for the app.</p>
</section>
"""
page("defectloop/index.html", "DefectLoop: snagging reports from your phone - Loaders Studios",
     "Say the snag, circle it on the photo and send a PDF snagging report before you leave site. 3 reports a month free on iPhone and Android.", DEFECT,
     head_extra=f'<link rel="stylesheet" href="{ver("/assets/defectloop.css")}">')

DEFECT_PRIVACY = """
<article class="legal container">
<h1>DefectLoop: privacy policy</h1>
<p class="updated">Last updated <time datetime="2026-12-22">22 December 2026</time></p>

<h2>Who we are</h2>
<p>The DefectLoop app is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). We are registered with the Information Commissioner's Office (registration ZC310438). For anything about your data, email <a href="mailto:support@loadersstudios.com?subject=DefectLoop%20privacy">support@loadersstudios.com</a>.</p>

<h2>The short version</h2>
<ul>
<li>No account, no adverts, no tracking and no advertising ID.</li>
<li>Your projects, entries, photos, logo and signature are kept on your phone. Nothing is sent to us.</li>
<li>A report leaves your phone only when you share or email it yourself.</li>
<li>If you buy DefectLoop Pro, Google Play or the App Store takes the payment. We never see your card or bank details.</li>
</ul>

<h2>What the app uses on your phone</h2>
<p>The camera and your photo library are used only when you add a photo to an entry or choose a logo. When you tap the microphone, DefectLoop uses your phone's own on-device speech recognition to turn what you say into text. The app asks for microphone and speech recognition permission for this. Speech is processed on your phone: DefectLoop does not send your voice or words to us or to any cloud service, and does not keep any audio. If your phone cannot recognise speech on the device, the app asks you to type instead. You can also use your keyboard's own dictation, under your phone maker's privacy policy.</p>

<h2>Phone backups</h2>
<p>Your phone's own backup or transfer settings, such as iCloud backup or moving to a new phone, may affect whether copies of DefectLoop's data exist. Apple and Google run those under their own privacy policies; we cannot see them. DefectLoop has no project backup of its own, and Restore purchases brings back Pro only, not your projects.</p>

<h2>Reports you send</h2>
<p>When you tap Share or Email, your phone's own share or mail screen opens with the PDF. You choose who gets it, and it goes through the app or mail account you pick. We never receive a copy.</p>

<h2>Other people in your photos and reports</h2>
<p>Site photos and reports can show or name other people. You decide what to capture and who to send it to, and you are responsible for following your site's rules and data protection law when you do.</p>

<h2>DefectLoop Pro and payments</h2>
<p>If you subscribe to DefectLoop Pro, Google Play (on Android) or the App Store (on iPhone) takes the payment. We never see or keep your card or bank details. The store tells the app whether your subscription is active, and the app keeps that answer on your phone. We have no account for you and no server, so we hold no record of your purchase; your purchase history is in your Google or Apple account.</p>

<h2>Google Play and the App Store</h2>
<p>Google Play and the App Store handle downloads and updates under Google's and Apple's own privacy policies. They may send us anonymous crash and performance reports, which we use only to fix problems.</p>

<h2>Emails to us</h2>
<p>If you email us, we use what you send only to answer you. We delete support emails 12 months after the last message.</p>

<h2>Children</h2>
<p>The app is a work tool for adults. It does not ask for any information about children.</p>

<h2>Your rights</h2>
<p>We hold nothing from the app about you, because it stays on your phone. For anything you have emailed us, you can ask what we hold, ask us to correct or delete it, or object to how we use it, by emailing <a href="mailto:support@loadersstudios.com?subject=DefectLoop%20privacy">support@loadersstudios.com</a>. You can also complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>

<h2>Changes</h2>
<p>If this policy changes, we update it here and change the date at the top.</p>
</article>
"""
page("defectloop/privacy/index.html", "DefectLoop privacy policy - Loaders Studios",
     "How the DefectLoop app by Loaders Studios Ltd handles data.", DEFECT_PRIVACY)

DEFECT_TERMS = """
<article class="legal container">
<h1>DefectLoop: terms of use</h1>
<p class="updated">Last updated <time datetime="2026-12-22">22 December 2026</time></p>

<h2>Who we are</h2>
<p>The DefectLoop app is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). Contact us at <a href="mailto:support@loadersstudios.com?subject=DefectLoop">support@loadersstudios.com</a>.</p>

<h2>Using the app</h2>
<p>The app is free to download. You may use it for your own work, including paid work for your clients. Please do not copy, resell or take apart the app itself.</p>

<h2>Free reports</h2>
<p>The free version allows 3 reports in each calendar month. A report counts the first time you open Share or Email for it, even if you then cancel on that screen. Previews never count, and sending the same report again does not count. Starting a new visit makes a new report. Unused free reports do not carry over to the next month.</p>

<h2>DefectLoop Pro</h2>
<p>DefectLoop Pro is a subscription sold through Google Play (Android) or the App Store (iPhone) at the price shown in the app before you buy. Monthly and yearly plans renew automatically until you cancel; payment is taken by the store when you confirm the purchase and at each renewal. Where the store offers a free trial (for example 14 days free), you are not charged during the free days, and the first payment is taken when the trial ends unless you cancel at least 24 hours before it ends. A free trial is available once per person or store account, as the store decides. You can cancel at any time in the Play Store (Payments and subscriptions) or on iPhone in Settings, then your name, then Subscriptions, at least 24 hours before the period ends; Pro stays on until the end of the period you have paid for. Refunds are handled under Google Play's or Apple's refund policy; you can also email <a href="mailto:support@loadersstudios.com?subject=DefectLoop%20Pro">support@loadersstudios.com</a> with your order number. Deleting the app does not cancel a subscription. Restore purchases brings back Pro on a new phone; it does not bring back projects. If Pro ends, your reports stay on your phone, reports you have already sent can still be sent again, and new reports no longer carry your logo and signature.</p>
<p>If you got DefectLoop from the App Store, Apple's <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Licensed Application End User Licence Agreement</a> also applies. Apple is not responsible for the app or for support; contact us instead.</p>

<h2>Your reports are yours</h2>
<p>What you record and the reports you make belong to you. You are responsible for what they say, for checking them before you send them, and for who you send them to.</p>

<h2>A record, not a verdict</h2>
<p>The app records what you saw and said and sorts it into a report. It does not inspect work, and it does not say whether anything meets building regulations, standards or a contract. Those judgements are yours.</p>

<h2>Keep your own copies</h2>
<p>Everything is kept on your phone only. If you delete the app, lose the phone or it breaks, what was in the app is gone. Share or email the reports you need to keep.</p>

<h2>Keeping it working</h2>
<p>We work hard to keep the app reliable, but it is provided as it is, and we may change or retire features. Nothing in these terms affects your legal rights as a consumer.</p>

<h2>The law</h2>
<p>These terms are governed by the law of England and Wales.</p>
</article>
"""
page("defectloop/terms/index.html", "DefectLoop terms of use - Loaders Studios",
     "Terms of use for the DefectLoop app by Loaders Studios Ltd.", DEFECT_TERMS)

SITE_PRIVACY = """
<article class="legal container">
<h1>Website privacy</h1>
<p class="updated">Last updated <time datetime="2026-12-13">13 December 2026</time></p>
<p style="margin-top:24px">This covers loadersstudios.com only. Each app has its own privacy policy on its own page.</p>

<h2>No cookies, no tracking</h2>
<p>This website sets no cookies and runs no analytics, advertising or tracking. Our fonts are stored on this site, so your browser does not contact Google or anyone else to show them.</p>

<h2>Loaders Lab games</h2>
<p>The games in <a href="/lab/">Loaders Lab</a> need no account and send nothing to us. If you save a game you made, it is kept in your own browser's storage on your device, and you can clear it in your browser settings. A challenge link holds your game's settings and title in the part of the address after the # sign, which your browser does not send to our host. Anyone you give the link to can see the title you chose, so keep personal details out of it.</p>

<h2>Hosting</h2>
<p>The site is hosted by GitHub Pages. GitHub may record visitors' IP addresses in its server logs to keep its service secure, under GitHub's own privacy statement.</p>

<h2>Emails</h2>
<p>If you email us, we use what you send only to answer you, and delete it 12 months after the last message.</p>

<h2>Who we are</h2>
<p>Loaders Studios Ltd, registered in England and Wales, company number 17225067, registered office 27 Old Gloucester Street, London, WC1N 3AX, ICO registration ZC310438. Email <a href="mailto:hello@loadersstudios.com">hello@loadersstudios.com</a>. You can complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>
</article>
"""
page("privacy/index.html", "Website privacy - Loaders Studios", "Privacy notice for loadersstudios.com.", SITE_PRIVACY)

POSTLARK_PRIVACY = """
<article class="legal container">
<h1>Postlark: privacy policy</h1>
<p class="updated">Last updated <time datetime="2026-12-16">16 December 2026</time></p>

<h2>Who we are</h2>
<p>Postlark: Life in the UK Test is made by Loaders Studios Ltd, a company registered in England and Wales (company number 17225067). We are registered with the Information Commissioner's Office (registration ZC310438). If you have a question about your information, email <a href="mailto:support@loadersstudios.com?subject=Postlark%20privacy">support@loadersstudios.com</a>.</p>

<h2>The short version</h2>
<ul>
<li>You can study without an account or an internet connection.</li>
<li>We do not receive your answers, scores or listening choices.</li>
<li>No adverts and no tracking.</li>
</ul>

<h2>Your progress</h2>
<p>The app saves your place on your phone or tablet, so you can come back to a lesson or question and see what to study next. It keeps your lesson progress, review dates, answers, results, questions to try again, dates, streaks, points, stamps and settings. It also remembers how many free mock tests you have used.</p>
<p>We cannot see or recover this information. It stays on your device until the app replaces an older result, you clear the app's storage or you uninstall the app. Deleting the app or clearing its storage removes all your progress. Android backup is switched off. On iPhone, your device backup may include the app's data, under your own Apple account.</p>

<h2>Listening</h2>
<p>The recordings come with the app. If you play a lesson or unit with the screen off, your phone can show its title, reader and playback controls on the lock screen, so someone looking at that screen might see what you are listening to. The app does not use your microphone.</p>

<h2>Sharing a result</h2>
<p>If you choose Share result, your device opens its sharing screen. The message includes the daily challenge number, your score, a line of coloured squares showing which answers you got right, and your streak. It leaves out the questions and the answers you chose. You decide whether to send it and which app to use. That app handles anything you send under its own privacy policy. We do not receive a copy.</p>

<h2>App stores and payments</h2>
<p>Postlark is free to download. Full access is an optional one-off in-app purchase. On iPhone the App Store takes the payment, and on Android Google Play does. We never see, receive or keep your card or bank details. The app asks the store on your device whether you own Full access, and we keep no record of the purchase. Apple handles installs, updates and purchases under <a href="https://www.apple.com/legal/privacy/">Apple's privacy policy</a>, and Google under <a href="https://policies.google.com/privacy">Google's privacy policy</a>. For a refund, ask the store you bought from.</p>

<h2>Emails to us</h2>
<p>If you email us, we receive your address and anything you include, and we use it only to reply and help you with the app. Our lawful basis is our legitimate interest in answering support requests. We delete support emails 12 months after the last message. Please leave out identity documents, immigration paperwork and test booking details. We do not need them to help you.</p>

<h2>Children</h2>
<p>The app is made for adults preparing for the Life in the UK test. It does not ask children for personal information.</p>

<h2>Your rights</h2>
<p>For information you have sent us, you can ask for a copy, ask us to correct or delete it, ask us to restrict its use, or object to how we use it, by emailing <a href="mailto:support@loadersstudios.com?subject=Postlark%20privacy">support@loadersstudios.com</a>. Your study record stays on your device, so we cannot search it for you. You can also complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk/make-a-complaint</a>.</p>

<h2>Changes</h2>
<p>If this policy changes, we update it here and change the date at the top.</p>
</article>
"""
page("life-in-uk/privacy/index.html", "Postlark privacy policy - Loaders Studios",
     "How the Postlark: Life in the UK Test app by Loaders Studios Ltd handles data.", POSTLARK_PRIVACY)

NOT_FOUND = """
<section class="hero container">
<h1>This page is still <span class="highlight">loading.</span></h1>
<p class="lead">Or it never existed. Either way, there is nothing here.</p>
<div class="actions"><a class="button" href="/">Back to the home page</a></div>
</section>
"""
page("404.html", "Page not found - Loaders Studios", "Page not found.", NOT_FOUND)
import v2
v2.build(OUT, relink, ver)
import postlark
postlark.build(OUT, relink, ver)
print("built")
