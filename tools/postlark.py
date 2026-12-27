"""The Postlark page: loadersstudios.com/life-in-uk/, a free Life in the UK mock test with the app below it.
Called from build.py. The page is tools/postlark.html; its look and test live in assets/postlark/ (page.css, mock.js).
The 72 questions in assets/postlark/mock.json come from Postlark's checked question bank: keep them in step with the app."""
import os, html, json
from stores import STORE, badges

FAQ = [
    ("What is in the Life in the UK test?", "24 questions about British values, history, traditions and everyday life. You have 45 minutes and need 18 right answers, which is 75%."),
    ("How much does the test cost?", "It costs £50 each time you take it. You book it on GOV.UK, at least 3 days ahead."),
    ("Are these the real test questions?", "No. The real questions are not published. We wrote these ourselves and checked every answer against the handbook, which the test is based on."),
    ("Is this mock test really free?", "Yes, all three on this page are free. There is no sign-up, and your answers stay in your browser."),
    ("What does Postlark cost?", "It's free to download, with 13 lessons and 5 starter mocks. One payment of £6.99 unlocks everything, or £4.99 from 5 to 31 January 2027. It is not a subscription."),
    ("Is Postlark on Android?", "Not yet. It's on iPhone today and the Android version is on its way."),
]


GUIDES = ["study-plan", "what-to-study", "history-dates", "government-and-law", "what-to-take"]  # tools/life-in-uk/<name>.html

# The app costs £4.99 from 5 to 31 January 2027 (from 08:00 UK, when Apple may switch), booked in App Store Connect. The pages change by themselves, both ways.
OLD_PRICE = "<b>£6.99 once</b>"
SALE = """<script>if(Date.now()>=Date.UTC(2027,0,5,8)&&Date.now()<Date.UTC(2027,1,1))document.querySelectorAll('.now-price').forEach(e=>e.textContent='£4.99 once until 31 January')</script>
</body>"""


def january(page):
    assert OLD_PRICE in page, "the price wording has changed: update OLD_PRICE"
    return page.replace(OLD_PRICE, '<b class="now-price">£6.99 once</b>').replace("</body>", SALE)


def build(out, relink, ver):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "postlark.html"), encoding="utf-8") as f:
        doc = january(f.read())
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "MobileApplication", "name": "Postlark: Life in the UK Test", "operatingSystem": "iOS",
         "applicationCategory": "EducationalApplication", "url": "https://loadersstudios.com/life-in-uk/",
         "installUrl": STORE["postlark"]["ios"], "publisher": {"@type": "Organization", "name": "Loaders Studios Ltd"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
    fills = {
        "CSS": ver("/assets/postlark/page.css"), "JS": ver("/assets/postlark/mock.js"), "MOCK": ver("/assets/postlark/mock.json"),
        "LD": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
        "BADGES": badges("postlark", "Postlark"),
        "FAQ": "\n".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in FAQ),
    }
    for key, value in fills.items():
        doc = doc.replace("{{" + key + "}}", value)
    path = "life-in-uk/index.html"
    with open(os.path.join(out, path), "w", encoding="utf-8") as f:
        f.write(relink(doc, path))
    for name in GUIDES:
        with open(os.path.join(here, "life-in-uk", name + ".html"), encoding="utf-8") as f:
            page = january(f.read())
        path = f"life-in-uk/{name}/index.html"
        os.makedirs(os.path.join(out, os.path.dirname(path)), exist_ok=True)
        with open(os.path.join(out, path), "w", encoding="utf-8") as f:
            f.write(relink(page, path))
