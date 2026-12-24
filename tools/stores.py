"""Official store badges and links, shared by build.py and v2.py.
Badges are Apple's and Google's own artwork, unchanged (Apple: Download_on_the_App_Store_Badge_US-UK_RGB_blk_092917,
Google: GetItOnGooglePlay_Badge_Web_color_English). Keep both the same height and never recolour or crop them.
Only list a store link once the app is live on that store."""

STORE = {
    "quizenshi": {"ios": "https://apps.apple.com/gb/app/quizenshi-anime-quiz-battles/id6845587491",
                  "play": "https://play.google.com/store/apps/details?id=com.quizenshi.app"},
    "homehum": {"ios": "https://apps.apple.com/gb/app/id6845997504",
                "play": "https://play.google.com/store/apps/details?id=com.loadersstudios.sleepsounds"},
    "defectloop": {"ios": "https://apps.apple.com/gb/app/defectloop-snagging-reports/id6846703426",
                   "play": "https://play.google.com/store/apps/details?id=com.loadersstudios.defectloop"},
    "postlark": {"ios": "https://apps.apple.com/gb/app/id6847297665"},
    "poundsleft": {"play": "https://play.google.com/store/apps/details?id=com.loadersstudios.poundsleft"},
}


def badges(app, name):
    """The store badges for one app, App Store first. Empty if the app is on no store yet."""
    links = STORE.get(app, {})
    out = []
    if "ios" in links:
        out.append(f'<a class="store-badge" href="{links["ios"]}" aria-label="Download {name} on the App Store">'
                   f'<img src="/assets/img/badges/app-store.svg" alt="Download on the App Store" width="120" height="40"></a>')
    if "play" in links:
        out.append(f'<a class="store-badge" href="{links["play"]}" aria-label="Get {name} on Google Play">'
                   f'<img src="/assets/img/badges/google-play.svg" alt="Get it on Google Play" width="135" height="40"></a>')
    return f'<div class="store-badges">{"".join(out)}</div>' if out else ""
