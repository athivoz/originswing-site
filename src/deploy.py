# Construit le dossier publié sur Cloudflare Pages
import os, re, shutil, json
SRC = '/home/user/os-v5/'; DST = '/home/user/originswing-site/public/'
SKIP = {'build.py', 'gen.py', 'deploy.py', 'pages.json', 'index.src.html', 'wcs.src.html', 'partials_header.html', 'partials_footer.html'}

import hashlib
ASSET_V = hashlib.md5(open(SRC + 'style.css', 'rb').read() + open(SRC + 'main.js', 'rb').read()).hexdigest()[:8]

def polish(h, rel):
    """Finitions communes : icônes, couleur de thème, chargement différé des images, vidéo d'accueil mobile."""
    R = '../' * rel.count('/')
    head = ''
    if 'rel="icon"' not in h:
        head += f'<link rel="icon" href="{R}img/os-embleme-imbrique-bleu.svg" type="image/svg+xml">\n'
    if 'apple-touch-icon' not in h:
        head += f'<link rel="icon" href="{R}favicon.ico" sizes="48x48">\n<link rel="apple-touch-icon" href="{R}img/apple-touch-icon.png">\n<link rel="manifest" href="{R}site.webmanifest">\n'
    if 'theme-color' not in h:
        head += '<meta name="theme-color" content="#1D54A0">\n'
    h = h.replace('</head>', head + '</head>', 1)
    def lazy(m):
        tag = m.group(0)
        if 'loading=' in tag or re.search(r'logo|embleme|pose\d|team-', tag):
            return tag
        return tag.replace('<img ', '<img loading="lazy" decoding="async" ', 1)
    h = re.sub(r'<img [^>]*>', lazy, h)
    h = h.replace('<video src="media/hero.mp4" poster="media/hero.jpg" autoplay muted loop playsinline></video>',
                  '<video poster="media/hero.jpg" autoplay muted loop playsinline><source src="media/hero-m.mp4" type="video/mp4" media="(max-width: 760px)"><source src="media/hero.mp4" type="video/mp4"></video>')
    h = re.sub(r'<p class="lvl-when">(.*?)</p>', lambda m: '<p class="lvl-when">' + re.sub(r'(\w+) &amp; (\w+)', r'\1&nbsp;&amp;&nbsp;\2', m.group(1)) + '</p>', h)
    h = re.sub(r'(href="(?:\.\./)*style\.css)"', r'\1?v=' + ASSET_V + '"', h)
    h = re.sub(r'(src="(?:\.\./)*main\.js)"', r'\1?v=' + ASSET_V + '"', h)
    if rel.startswith('location-salle/'):
        h = h.replace('href="../contact/"', 'href="../contact/?demande=salle#formulaire"')
    return h

if os.path.exists(DST): shutil.rmtree(DST)

NB_WORDS = ['69800 Saint-Priest', 'Saint-Priest', 'Part-Dieu', 'Hôtel-Dieu', '07 63 41 88 03']
def nobreak(h):
    i = h.find('<body')
    if i < 0: return h
    head, body = h[:i], h[i:]
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', body, flags=re.S)
    def txt(m):
        t = m.group(1)
        for w in NB_WORDS:
            t = t.replace(w, '<span class="nw">' + w + '</span>')
        return '>' + t + '<'
    for k in range(0, len(parts), 2):
        parts[k] = re.sub(r'>([^<>]+)<', txt, parts[k])
    return head + ''.join(parts)

for dp, dn, fn in os.walk(SRC):
    dn[:] = [d for d in dn if not d.startswith('.') and d != '__pycache__']
    for f in fn:
        if f in SKIP or f.startswith('.'): continue
        s = os.path.join(dp, f); rel = os.path.relpath(s, SRC); d = os.path.join(DST, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if f.endswith('.html'):
            h = open(s).read()
            h = h.replace(' data-soon', '')
            h = re.sub(r'href="((?:\.\./)*)index\.html', lambda m: 'href="' + (m.group(1) or './'), h)
            h = polish(h, rel)
            h = nobreak(h)
            h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<script>document.documentElement.classList.add("js")</script>\n<link rel="preload" href="/fonts/titre-bold.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="/fonts/script.woff2" as="font" type="font/woff2" crossorigin>', 1)
            open(d, 'w').write(h)
        else:
            shutil.copy2(s, d)
pages = json.load(open(SRC + 'pages.json'))
prio = {'': '1.0'}
urls = ''.join(f'<url><loc>https://originswing.fr/{p}</loc><lastmod>{m}</lastmod></url>\n' for p, m in pages)
open(DST + 'sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
open(DST + 'robots.txt', 'w').write('User-agent: *\nAllow: /\n\nSitemap: https://originswing.fr/sitemap.xml\n')
R = """# Anciennes adresses WordPress -> nouvelles pages (301)
/stages-evenements/ /evenements/ 301
/evenements/atelier-ragga-dancehall/ /evenements/ 301
/evenements/atelier-hip-hop/ /evenements/ 301
/evenements/cours-competition/ /evenements/ 301
/evenements/categorie/* /evenements/ 301
/evenements/liste/* /evenements/ 301
/evenements/mois/* /evenements/ 301
/evenement/* /evenements/ 301
/events_category/* /evenements/ 301
/cours-de-fitness/ /cours-de-danse/ 301
/book-appointment/ /cours-particulier/ 301
/my-bookings/ /cours-particulier/ 301
/cancel-appointment/ /cours-particulier/ 301
/cancel-payment/ /cours-particulier/ 301
/appointment-cancellation-confirmation/ /cours-particulier/ 301
/politique-de-confidentialite/ /mentions-legales/ 301
/reglement-interieur/ /mentions-legales/ 301
/author/* /blog/ 301
/feed/ /blog/ 301
/comments/feed/ /blog/ 301
/sitemap_index.xml /sitemap.xml 301
/page-sitemap.xml /sitemap.xml 301
/post-sitemap.xml /sitemap.xml 301
/wp-sitemap.xml /sitemap.xml 301
"""
open(DST + '_redirects', 'w').write(R)
HEADERS_EXTRA = True
open(DST + '_headers', 'w').write("""/*
  Access-Control-Allow-Origin: *
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/media/*
  Cache-Control: public, max-age=2592000
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
  Content-Type: font/woff2
/img/*
  Cache-Control: public, max-age=2592000
""")
n = sum(len(f) for _, _, f in os.walk(DST)); print('fichiers', n)

# types MIME explicites (Direct Upload ne les déduit pas toujours)
import glob as _g
_x=[f'/media/{os.path.basename(m)}\n  Content-Type: video/mp4' for m in sorted(_g.glob(DST+'media/*.mp4'))]+['/wp-content/uploads/2026/05/Planning-Origin-Swing-2026-2027.pdf\n  Content-Type: application/pdf']
open(DST+'_headers','a').write('\n'.join(_x)+'\n')
