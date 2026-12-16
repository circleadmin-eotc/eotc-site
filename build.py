#!/usr/bin/env python3
"""Build the end of the circle site.

All content lives in the CONTENT section below. Edit it, then run:
    python3 build.py            -> public/   (clean URLs, for Cloudflare)
    python3 build.py preview    -> preview/  (relative links, opens from any folder)
"""
import html, os, shutil, sys

# ====================================================================
# CONTENT
# ====================================================================
EMAIL = "eotcrecords@gmail.com"
TAGLINE = "901 / 662 / USA / EARTH"

CIRCLE = [  # footer "The Circle"
    ("End Of The Circle", "about/", False),
    ("Ninth Circle Audio", "https://ninthcircleaudio.com", True),
    ("Section 901", "https://section901.com", True),
    ("Alacrity Coffee", None, True),  # domain to confirm
]

# template: "mini" = artist's own mini-site, "simple" = about/release/shop,
#           "tribute" = bio / release / archive gallery, "external" = links out
ARTISTS = [
    dict(slug="arvada", name="Arvada", template="tribute"),
    dict(slug="austin-wyatt", name="Austin Wyatt", template="simple"),
    dict(slug="banales", name="Banales", template="simple",
         hero="assets/img/banales-hero.jpg", hero_pos="center 42%",
         hero_alt="Banales playing live, the vocalist mid-scream in front of a projected sky"),
    dict(slug="constant-disrepair", name="Constant Disrepair", template="mini"),
    dict(slug="devices-divide-us", name="Devices Divide Us", template="tribute",
         bio=["A discography that never got its due, coming to End Of The Circle."]),
    dict(slug="hillkrunk", name="Hillkrunk", template="tribute"),
    dict(slug="lombardi", name="Lombardi", template="mini", domain="musicbylombardi.com",
         photo="assets/img/lombardi-hero.jpg", photo_pos="center 30%",
         photo_alt="Lombardi seated by a tall window, hood up and head in his hands, beside a potted plant"),
    dict(slug="my-surrender", name="My Surrender", template="tribute",
         hero="assets/img/my-surrender-hero.jpg",
         hero_alt="My Surrender, four band members in front of a graffitied brick wall reading There is a question, this is the answer",
         status="Memphis hardcore, 2000–2004",
         bio=["My Surrender was a Memphis hardcore band, active from 2000 to 2004.",
              "Their recordings are being remastered and reissued on End Of The Circle, "
              "starting with Colors For The American Home."]),
    dict(slug="omb-nsane", name="OMB NSane", template="mini"),
    dict(slug="piston-honda", name="Piston Honda", template="tribute"),
    dict(slug="spite-house", name="Spite House", template="simple"),
]

# sort key = original release date (YYYY-MM), newest first
RELEASES = [
    dict(cat="EOTC002", artist="banales", title="Where Do You Bloom?", orig="2026-12",
         cover="assets/img/banales-where-do-you-bloom.jpg",
         info="2026 · EP · Digital", note="Forthcoming"),
    dict(cat="EOTC003", artist="lombardi", title="Sounds From The Garden", orig="2026-07",
         cover="assets/img/lombardi-sounds-from-the-garden.jpg",
         info="Orig. 2026 · EOTC reissue · Digital"),
    dict(cat="EOTC001", artist="my-surrender", title="Colors For The American Home", orig="2003-02",
         cover="assets/img/my-surrender-colors-for-the-american-home.jpg",
         info="Orig. Feb 2003 · Remastered 2026 · Digital", note="Forthcoming"),
]

HERO = [
    dict(kicker="EOTC001 · Vault reissue · Memphis hardcore 2000–2004",
         title="My Surrender",
         body="Colors For The American Home (2003), remastered and released properly for the first time — with the original insert art and an archive of the band.",
         cta="The release", href="artists/my-surrender/#release",
         photo="My Surrender — archival live photo, full bleed",
         img="assets/img/my-surrender-hero.jpg",
         alt="My Surrender, four band members in front of a graffitied brick wall reading There is a question, this is the answer"),
    dict(kicker="EOTC002 · New release", title="Banales",
         body="Where Do You Bloom? — the new EP. Release date to be announced.",
         cta="Banales", href="artists/banales/",
         photo="Banales — press photo, full bleed",
         img="assets/img/banales-hero.jpg", pos="center 42%",
         alt="Banales playing live, the vocalist mid-scream in front of a projected sky"),
    dict(kicker="EOTC003 · Reissue", title="Lombardi",
         body="Sounds From The Garden, now on End Of The Circle.",
         cta="Sounds From The Garden", href="artists/lombardi/#music",
         photo="Lombardi — artist photo, full bleed",
         img="assets/img/lombardi-hero.jpg", pos="center 32%",
         alt="Lombardi seated by a tall window, hood up and head in his hands, beside a potted plant"),
]

MERCH = [  # placeholders until the store is chosen
    ("Shirt", "Apparel"), ("Hoodie", "Apparel"), ("Mug", "Home"),
    ("Poster", "Print"), ("Tote bag", "Accessories"), ("Record", "Music"),
]

# ====================================================================
# BUILD
# ====================================================================
NAV = [("About", "about/"), ("Artists", "artists/"), ("Releases", "releases/"),
       ("Events", "events/"), ("Shop", "shop/"), ("Contact", "contact/")]
A = {a["slug"]: a for a in ARTISTS}
e = html.escape
MODE = "preview" if len(sys.argv) > 1 and sys.argv[1] == "preview" else "prod"


def link(target, here):
    """target: site path like 'artists/x/' or '' (home); here: path of the page being built."""
    if target is None:
        return "#"
    if target.startswith(("http://", "https://", "mailto:")):
        return target
    frag = ""
    if "#" in target:
        target, frag = target.split("#", 1)
        frag = "#" + frag
    if MODE == "prod":
        return "/" + target + frag
    depth = here.count("/")
    rel = "../" * depth + target
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    return rel + frag


def asset(p, here):
    return "/" + p if MODE == "prod" else "../" * here.count("/") + p


def photo(src, alt, here, label, cls="", dark=False, pos=None):
    """Real image if we have one, otherwise a labelled placeholder."""
    if src:
        style = f' style="object-position:{pos}"' if pos else ""
        return f'<img class="cover {cls}" src="{asset(src, here)}" alt="{e(alt)}"{style}>'
    return ph(label, cls, dark)


def ph(label, cls="", dark=False):
    return f'<div class="ph {cls}{" dark" if dark else ""}" role="img" aria-label="Photo to come: {e(label)}"><span>{e(label)}</span></div>'


def header(here, current, over=False):
    items = "".join(
        f'<a href="{link(p, here)}"{" aria-current=page" if p == current else ""}>{n.upper()}</a>'
        for n, p in NAV)
    cls = "over" if over else "solid"
    return (f'<header class="site-header wrap {cls}"><a class="wordmark" href="{link("", here)}">end of the circle</a>'
            f'<nav class="nav" aria-label="Main">{items}</nav></header>')


def footer(here):
    circle = ""
    for name, target, ext in CIRCLE:
        href = link(target, here)
        circle += f'<a href="{href}">{e(name)}{" ↗" if ext else ""}</a>'
    index = "".join(f'<a href="{link(p, here)}">{n}</a>' for n, p in NAV[1:5])
    return f'''<footer class="site-footer dark wrap">
<div class="top">
  <div class="brand"><span class="wordmark">end of the circle</span><span class="tag">{TAGLINE}</span></div>
  <div class="cols">
    <div class="col"><span class="label">The Circle</span>{circle}</div>
    <div class="col"><span class="label">Index</span>{index}</div>
    <div class="col"><span class="label">Contact</span><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{link("contact/", here)}">Contact page</a></div>
  </div>
</div>
<div class="bottom mono"><span>&copy; End Of The Circle</span><span>All artist revenue goes to the artists</span></div>
</footer>'''


def page(here, title, body, current=None, over=False, scripts=""):
    full = "end of the circle" if title is None else f"{title} — end of the circle"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="claude:search" content="Website for End Of The Circle, an independent record label and creative collective. Black-and-white gallery-style pages for artists, releases, events, shop, about and contact, with photo placeholders. Similar to an indie hardcore label site.">
<meta name="description" content="End Of The Circle — independent records and more from the Memphis area.">
<meta name="robots" content="noindex, nofollow">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400;500;600&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap">
<link rel="stylesheet" href="{asset("assets/css/site.css", here)}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{header(here, current, over)}
<main id="main">
{body}
</main>
{footer(here)}
{scripts}
</body>
</html>
'''


def release_tile(r, here):
    a = A[r["artist"]]
    note = f' · {r["note"]}' if r.get("note") else ""
    return f'''<a class="tile" href="{link(f"artists/{a['slug']}/#release", here)}">
  {photo(r.get("cover"), f"{a['name']} — {r['title']} cover art", here, f"{a['name']} — {r['title']} cover art", "sq")}
  <div class="meta"><span class="cat mono">{r["cat"]}{e(note)}</span><span class="artist">{e(a["name"])}</span>
  <span class="title">{e(r["title"])}</span><span class="info mono">{e(r["info"])}</span></div></a>'''


def releases_sorted():
    return sorted(RELEASES, key=lambda r: r["orig"], reverse=True)


def goods_grid(label_prefix=""):
    tiles = "".join(f'''<div class="tile goods">{ph(f"{label_prefix}{n} — product photo", "portrait")}
<div class="meta"><span class="name">{e(n)}</span><span class="type mono">{e(t)} · Coming 2027</span></div></div>'''
                    for n, t in MERCH)
    return f'<div class="grid6">{tiles}</div>'


# ---------- pages ----------
def build_home():
    here = ""
    slides, dots = "", ""
    for k, s in enumerate(HERO):
        slides += f'''<div class="slide{" on" if k == 0 else ""}" aria-roledescription="slide" aria-label="{k+1} of {len(HERO)}">
  {photo(s.get("img"), s.get("alt", ""), here, s["photo"], dark=True, pos=s.get("pos"))}
  <div class="copy wrap"><div class="text">
    <span class="kicker mono">{e(s["kicker"])}</span><h2>{e(s["title"])}</h2><p>{e(s["body"])}</p>
    <div><a class="btn light" href="{link(s["href"], here)}">{e(s["cta"])}</a></div>
  </div>
  </div></div>'''
        dots += f'<button type="button" aria-label="Show slide {k+1}"></button>'
    controls = ('<div class="controls-wrap wrap">'
                '<div class="controls"><button type="button" data-prev aria-label="Previous slide"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M10 3L5 8l5 5"/></svg></button>'
                '<span class="count mono">01 / 03</span><button type="button" data-next aria-label="Next slide"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 3l5 5-5 5"/></svg></button></div></div>')
    hero = f'''<section class="hero dark" aria-roledescription="carousel" aria-label="Featured">
{slides}{controls}<div class="dots">{dots}</div></section>'''

    rel = "".join(release_tile(r, here) for r in releases_sorted()[:3])
    ig = "".join(f'<div>{ph("Instagram post", "sq", dark=True)}</div>' for _ in range(6))
    body = f'''{hero}
<section class="section wrap" aria-labelledby="h-rel">
  <div class="sec-head"><h2 id="h-rel">Releases</h2><a class="label" href="{link("releases/", here)}">View the archive →</a></div>
  <div class="grid3">{rel}</div>
</section>
<section class="section wrap" aria-labelledby="h-shop">
  <div class="sec-head"><h2 id="h-shop">Shop</h2><a class="label" href="{link("shop/", here)}">All goods →</a></div>
  {goods_grid()}
</section>
<section class="section wrap" aria-labelledby="h-ig">
  <div class="sec-head"><h2 id="h-ig">From the field</h2><span class="label note">Instagram</span></div>
  <div class="grid6 tight">{ig}</div>
</section>'''
    return here, page(here, None, body, over=True, scripts=f'<script src="{asset("assets/js/hero.js", here)}"></script>')


def build_artists():
    here = "artists/"
    tiles = ""
    for a in ARTISTS:
        href = a["url"] if a["template"] == "external" else link(f"artists/{a['slug']}/", here)
        tiles += f'''<a class="tile" href="{href}">{ph(f"{a['name']} — artist photo", "portrait")}
<div class="meta"><span class="artist">{e(a["name"])}{" ↗" if a["template"] == "external" else ""}</span></div></a>'''
    body = f'''<div class="wrap intro"><h1>Artists</h1><p>Bands and artists — past, present and forthcoming.</p></div>
<section class="section wrap" aria-label="Roster"><div class="grid4">{tiles}</div></section>'''
    return here, page(here, "Artists", body, current="artists/")


def artist_releases(a):
    return [r for r in releases_sorted() if r["artist"] == a["slug"]]


def release_feature(a, here):
    rs = artist_releases(a)
    if not rs:
        return f'''<section class="section wrap" id="release" aria-labelledby="h-r"><div class="sec-head"><h2 id="h-r">Release</h2></div>
<div class="feature">{ph(f"{a['name']} — release cover art", "sq")}<div class="text"><span class="mono note">Release details to come</span></div></div></section>'''
    r = rs[0]
    note = f'<span class="mono note">{e(r["note"])}</span>' if r.get("note") else ""
    return f'''<section class="section wrap" id="release" aria-labelledby="h-r"><div class="sec-head"><h2 id="h-r">Release</h2></div>
<div class="feature">{photo(r.get("cover"), f"{a['name']} — {r['title']} cover art", here, f"{a['name']} — {r['title']} cover art", "sq")}
<div class="text"><span class="mono note">{r["cat"]}</span><h3>{e(r["title"])}</h3><span class="mono note">{e(r["info"])}</span>{note}
<p class="note" style="margin:0">Listening and ordering links go here at release.</p></div></div></section>'''


def bio_html(a):
    paras = a.get("bio") or ["Bio to come."]
    return "".join(f"<p>{e(p)}</p>" for p in paras)


def build_artist(a):
    here = f"artists/{a['slug']}/"
    t = a["template"]
    status = f'<div class="status mono">{e(a["status"])}</div>' if a.get("status") else ""
    back = f'<div class="wrap" style="padding-top:40px"><a class="label" href="{link("artists/", here)}">← All artists</a></div>'

    if t == "mini":
        sub = "".join(f'<a class="label" href="#{s.lower()}">{s}</a>' for s in ["Music", "Events", "Shop", "About"])
        body = f'''<div class="mini-mark wrap"><h1>{e(a["name"])}</h1>{status}</div>
<nav class="mini-nav wrap" aria-label="{e(a['name'])}">{sub}</nav>
<section class="section wrap" id="music" aria-labelledby="h-m"><div class="sec-head"><h2 id="h-m">Music</h2></div>
<div class="feature">{photo((artist_releases(a)[:1] or [{}])[0].get("cover"), f"{a['name']} — current release cover art", here, f"{a['name']} — current release cover art", "sq")}
<div class="text">{"".join(f'<span class="mono note">{r["cat"]}</span><h3>{e(r["title"])}</h3><span class="mono note">{e(r["info"])}</span>' for r in artist_releases(a)[:1]) or '<span class="mono note">Music to come</span>'}</div></div>
<div style="margin-top:40px">{ph(f"{a['name']} — music video still (embed goes here)", "wide", dark=True)}</div></section>
<section class="section wrap" id="events" aria-labelledby="h-e"><div class="sec-head"><h2 id="h-e">Events</h2></div><p class="empty">No dates announced.</p></section>
<section class="section wrap" id="shop" aria-labelledby="h-s"><div class="sec-head"><h2 id="h-s">Shop</h2></div>{goods_grid(a["name"] + " ")}</section>
<section class="section wrap" id="about" aria-labelledby="h-a"><div class="sec-head"><h2 id="h-a">About</h2></div><div class="feature">{photo(a.get("photo"), a.get("photo_alt", ""), here, f"{a['name']} — band/artist photo", "land", pos=a.get("photo_pos"))}<div class="prose">{bio_html(a)}</div></div></section>
<span id="release"></span>{back}'''
    elif t == "simple":
        body = f'''<div class="artist-hero dark">{photo(a.get("hero"), a.get("hero_alt", ""), here, f"{a['name']} — hero photo, full width", dark=True, pos=a.get("hero_pos"))}<div class="name wrap"><h1>{e(a["name"])}</h1>{status}</div></div>
<section class="section wrap" aria-labelledby="h-a"><div class="sec-head"><h2 id="h-a">About</h2></div><div class="prose">{bio_html(a)}</div></section>
{release_feature(a, here)}
<section class="section wrap" aria-labelledby="h-s"><div class="sec-head"><h2 id="h-s">Shop</h2></div>{goods_grid(a["name"] + " ")}</section>{back}'''
    else:  # tribute
        gallery = "".join(f"<div>{ph(a['name'] + f' — archive item {k}', 'sq')}</div>" for k in range(1, 9))
        body = f'''<div class="artist-hero dark">{photo(a.get("hero"), a.get("hero_alt", ""), here, f"{a['name']} — hero photo, full width", dark=True, pos=a.get("hero_pos"))}<div class="name wrap"><h1>{e(a["name"])}</h1>{status}</div></div>
<section class="section wrap" aria-labelledby="h-b"><div class="bio-center"><h2 id="h-b" class="label" style="margin:0 0 28px">Bio</h2><div class="prose">{bio_html(a)}</div></div></section>
{release_feature(a, here)}
<section class="section wrap" aria-labelledby="h-g"><div class="sec-head"><h2 id="h-g">Archive</h2><span class="label note">Photos, flyers, merch, ephemera</span></div><div class="grid4">{gallery}</div></section>{back}'''
    return here, page(here, a["name"], body, current="artists/")


def build_releases():
    here = "releases/"
    tiles = "".join(release_tile(r, here) for r in releases_sorted())
    body = f'''<div class="wrap intro"><h1>Releases</h1><p>Every release, new and from the vault, in the order it first came out.</p></div>
<section class="section wrap" aria-label="All releases"><div class="grid3">{tiles}</div></section>'''
    return here, page(here, "Releases", body, current="releases/")


def build_events():
    here = "events/"
    body = '''<div class="wrap intro"><h1>Events</h1><p>Shows, openings, listening parties and pop-ups.</p></div>
<section class="section wrap" aria-label="Upcoming events"><div class="sec-head"><h2>Upcoming</h2></div><p class="empty">No dates announced yet.</p></section>'''
    return here, page(here, "Events", body, current="events/")


def build_shop():
    here = "shop/"
    body = f'''<div class="wrap intro"><h1>Shop</h1><p>Shirts, prints and records. The shop opens in 2027.</p></div>
<section class="section wrap" aria-label="Goods"><div class="sec-head"><h2>Goods</h2></div>{goods_grid()}</section>'''
    return here, page(here, "Shop", body, current="shop/")


def build_about():
    here = "about/"
    rows = ""
    for name, target, ext in CIRCLE[1:]:
        rows += f'<li><a class="ext" href="{link(target, here)}">{e(name)} ↗</a></li>'
    body = f'''<div class="wrap intro"><h1>About</h1><p>End Of The Circle is an independent creative circle from the Memphis area.</p></div>
<section class="section wrap" aria-labelledby="h-w"><div class="sec-head"><h2 id="h-w">The circle</h2></div>
<div class="feature" style="align-items:start">{ph("End Of The Circle — studio / workshop photo", "land")}
<div class="prose">
<p>Records first: new music, and the vault — Memphis-area recordings that never got a proper release.</p>
<p>Around the records sit the other houses of the circle: audio and coffee.</p>
<p>The circle keeps its own lights on. All artist revenue goes to the artists.</p>
<ul style="list-style:none;padding:0;margin:24px 0 0;display:flex;flex-direction:column;gap:10px" class="label">{rows}</ul>
</div></div></section>'''
    return here, page(here, "About", body, current="about/")


def build_contact():
    here = "contact/"
    body = f'''<div class="wrap intro"><h1>Contact</h1><p>Artists, press, partners and orders.</p></div>
<section class="section wrap" aria-label="Contact"><div class="sec-head"><h2>Email</h2></div>
<p style="font-size:clamp(22px,3vw,36px);font-weight:300;margin:0"><a href="mailto:{EMAIL}">{EMAIL}</a></p></section>'''
    return here, page(here, "Contact", body, current="contact/")


def build_404():
    here = ""
    body = f'''<div class="wrap intro"><h1>Not found</h1><p>That page isn't here. <a href="{link("", here)}" style="text-decoration:underline">Back to the start.</a></p></div>'''
    return "404.html", page(here, "Not found", body)


def main():
    out = "preview" if MODE == "preview" else "public"
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree("src", out)
    pages = [build_home(), build_artists(), build_releases(), build_events(),
             build_shop(), build_about(), build_contact(), build_404()]
    pages += [build_artist(a) for a in ARTISTS if a["template"] != "external"]
    for here, htmltext in pages:
        path = os.path.join(out, here if here.endswith(".html") else here + "index.html")
        os.makedirs(os.path.dirname(path) or out, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(htmltext)
    print(f"built {len(pages)} pages into {out}/")


if __name__ == "__main__":
    main()
