# Construit le dossier publié sur Cloudflare Pages
import os, re, shutil, json
SRC = '/home/user/os-v5/'; DST = '/home/user/originswing-site/public/'
SKIP = {'build.py', 'gen.py', 'deploy.py', 'pages.json', 'index.src.html', 'wcs.src.html', 'partials_header.html', 'partials_footer.html'}
if os.path.exists(DST): shutil.rmtree(DST)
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
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/media/*
  Cache-Control: public, max-age=2592000
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/img/*
  Cache-Control: public, max-age=2592000
""")
n = sum(len(f) for _, _, f in os.walk(DST)); print('fichiers', n)

# types MIME explicites (Direct Upload ne les déduit pas toujours)
import glob as _g
_x=['/fonts/*\n  Content-Type: font/woff2']+[f'/media/{os.path.basename(m)}\n  Content-Type: video/mp4' for m in sorted(_g.glob(DST+'media/*.mp4'))]+['/wp-content/uploads/2026/05/Planning-Origin-Swing-2026-2027.pdf\n  Content-Type: application/pdf']
open(DST+'_headers','a').write('\n'.join(_x)+'\n')
