# Génère toutes les pages du site à partir des contenus actuels d'originswing.fr
import runpy, re, os, html, json, sys, hashlib, urllib.request
sys.path.insert(0, '/home/user/tools')
from extract import blocks
B = runpy.run_path('/home/user/os-v5/build.py')
logo, PL, PR, EMB, lab, ld, faq_html, team, BUSINESS = (B[k] for k in ('logo', 'PL', 'PR', 'EMB', 'lab', 'ld', 'faq_html', 'team', 'BUSINESS'))
HEADER = open('/home/user/os-v5/partials_header.html').read()
FOOTER = open('/home/user/os-v5/partials_footer.html').read()
ROOT = '/home/user/os-v5/'
SITE = 'https://originswing.fr/'
INSCR = 'https://app.dansemanager.fr/inscription/origin-swing/saison-2026-2027'
PAGES = []  # (path, lastmod) pour le sitemap

def esc(s): return html.escape(s, quote=True)

# ---------- nettoyage des contenus repris ----------
def clean(h):
    h = re.sub(r'<(strong|em|b|i|br)\b[^>]*?(/?)>', r'<\1\2>', h)
    h = h.replace('<br/>', '<br>')
    h = re.sub(r'<a href="https?://(www\.)?originswing\.fr/([^"]*)"', lambda m: f'<a href="{{{{R}}}}{m.group(2)}"', h)
    h = re.sub(r'<a href="(https?://[^"]*)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = re.sub(r'<a>(.*?)</a>', r'\1', h)
    return h.strip()

def local_media(url):
    m = re.search(r'originswing\.fr/(wp-content/uploads/[^?#"]+)', url)
    if not m: return url
    rel = m.group(1)
    dst = ROOT + rel
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            urllib.request.urlretrieve('https://originswing.fr/' + rel, dst)
        except Exception as e:
            print('  ! image', rel, e)
    return '{{R}}' + rel

def prose(bl, h1_skip=True):
    out, ul = [], []
    def flush():
        if ul: out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in ul) + '</ul>'); ul.clear()
    for b in bl:
        t = b[0]
        if t == 'li': ul.append(clean(b[1])); continue
        flush()
        if t == 'h1' and h1_skip: continue
        if t in ('h2', 'h1'): out.append(f'<h2 class="t-h2">{clean(b[1])}</h2>')
        elif t in ('h3', 'h4'): out.append(f'<h3>{clean(b[1])}</h3>')
        elif t == 'p': out.append(f'<p>{clean(b[1])}</p>')
        elif t == 'blockquote': out.append(f'<blockquote>{clean(b[1])}</blockquote>')
        elif t == 'img': out.append(f'<figure><img src="{local_media(b[2])}" alt="{esc(b[1])}" loading="lazy"></figure>')
        elif t == 'btn':
            href = b[2]
            if href.startswith('#'): continue
            href = clean(f'<a href="{href}">')[9:-2] if 'originswing.fr' in href else href
            ext = '' if href.startswith('{{R}}') else ' target="_blank" rel="noopener"'
            out.append(f'<p><a class="btn btn-blue" href="{href}"{ext}>{esc(b[1])}</a></p>')
    flush()
    return '\n'.join(out)

def section(bl, start, stop_prefixes=()):
    """Blocs entre le titre qui commence par `start` et le titre suivant."""
    out, on = [], False
    for b in bl:
        if b[0] in ('h1', 'h2', 'h3'):
            if on: break
            if b[1].lower().startswith(start.lower()): on = True; continue
        elif on: out.append(b)
    return out

# ---------- gabarit ----------
def head(title, desc, path, R, ldj='', og=None, cls='page-prose'):
    url = SITE + path
    ogi = og or SITE + 'media/hero.jpg'
    return f'''<!DOCTYPE html>
<html lang="fr" data-root="{{{{R}}}}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogi}">
<meta property="og:locale" content="fr_FR">
<link rel="icon" href="{{{{R}}}}img/os-embleme-imbrique-bleu.svg" type="image/svg+xml">
<link rel="preload" href="{{{{R}}}}fonts/titre-bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{{{{R}}}}fonts/roboto-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{{{{R}}}}style.css">
{f'<script type="application/ld+json">{ldj}</script>' if ldj else ''}
</head>
<body class="{cls}">
{{{{HEADER}}}}
<main id="main">
'''

TAIL = '''</main>
{{FOOTER}}
<script src="{{R}}vendor/gsap.min.js"></script>
<script src="{{R}}vendor/ScrollTrigger.min.js"></script>
<script src="{{R}}vendor/lenis.min.js"></script>
<script src="{{R}}main.js"></script>
</body>
</html>
'''

def crumbs(items):
    out = ['<a href="{{H}}">Accueil</a>']
    for name, href in items:
        out.append('<span>/</span>' + (f'<a href="{{{{R}}}}{href}">{esc(name)}</a>' if href else f'<span aria-current="page">{esc(name)}</span>'))
    return '<nav class="crumbs" aria-label="Fil d\'Ariane">' + ''.join(out) + '</nav>'

def bc_ld(items):
    el = [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE}]
    for i, (n, href) in enumerate(items):
        el.append({"@type": "ListItem", "position": i + 2, "name": n, "item": SITE + href})
    return {"@type": "BreadcrumbList", "itemListElement": el}

def phero(h1, lao, sub, cr, lead=''):
    return f'''<section class="phero" id="top">
  <div class="wrap">
    {crumbs(cr)}
    <h1><span class="phero-kicker">{h1}</span><span class="t-title">{lao}</span></h1>
    {f'<p class="t-sub">{sub}</p>' if sub else ''}
    {f'<p class="phero-lead">{lead}</p>' if lead else ''}
  </div>
</section>
'''

NEWSLETTER = '''<!-- NEWSLETTER (module dansemanager : style et textes du formulaire se règlent dans Marketing > Contacts > Formulaire d’abonnement).
     « nl-longue » : l'écran reste fixe pendant l'ouverture. Dates : à tenir à jour ici ; une date passée disparaît seule. -->
<section class="nl" id="newsletter" aria-label="S’abonner à la newsletter">
  <div class="nl-scene">
    <div class="nl-mur" aria-hidden="true"><div class="nl-clips"><video src="{{R}}media/v-s3.mp4?v=5" poster="{{R}}media/v-s3.jpg?v=5" muted loop playsinline preload="none"></video><video class="nl-couple" src="{{R}}media/v-s5.mp4?v=5" poster="{{R}}media/v-s5.jpg?v=5" muted loop playsinline preload="none"></video><video src="{{R}}media/v-s2.mp4?v=5" poster="{{R}}media/v-s2.jpg?v=5" muted loop playsinline preload="none"></video></div></div>
    <svg class="nl-par nl-g" viewBox="69.8 69.8 69.7 140" aria-hidden="true"><path d="M139.5,197.9c-3.7-.7-7.1-1.9-10.2-3.8-5-3-9.2-7.2-12.6-12.5-3.4-5.3-5.9-11.6-7.6-18.9-1.7-7.3-2.6-15.3-2.6-24s.9-16.4,2.6-23.4c1.7-7.1,4.3-13.2,7.6-18.3,3.4-5.1,7.6-9.1,12.6-11.9,3.1-1.8,6.5-2.9,10.2-3.6v-11.7c-8.2.6-15.9,2.2-23.2,4.8-9.4,3.4-17.6,8.1-24.4,14.2-6.9,6.1-12.3,13.4-16.2,21.9-3.9,8.5-5.9,17.9-5.9,28.1s2,20,5.9,28.7c3.9,8.7,9.4,16.2,16.2,22.5,6.9,6.3,15,11.2,24.4,14.8,7.3,2.7,15,4.4,23.2,5v-11.8Z"/></svg>
    <svg class="nl-par nl-d" viewBox="172.6 69.7 69.6 139.9" aria-hidden="true"><path d="M236.3,110.6c-4-8.4-9.4-15.7-16.3-21.8-6.9-6.1-15.1-10.8-24.4-14.3-7.2-2.6-14.9-4.2-23-4.8v11.8c3.6.7,7,1.8,10,3.5,5,2.8,9.2,6.8,12.6,11.9,3.4,5.1,5.9,11.2,7.7,18.3,1.8,7.1,2.6,14.9,2.6,23.4s-.9,16.7-2.6,24c-1.8,7.3-4.3,13.6-7.7,18.9-3.4,5.3-7.6,9.5-12.6,12.5-3.1,1.8-6.4,3-10,3.8v11.8c4.6-.4,9.1-1,13.4-2,6.6-1.6,12.8-3.8,18.5-6.7,5.7-2.9,10.9-6.5,15.5-10.6,4.6-4.2,8.6-8.9,11.9-14.2,3.3-5.3,5.9-11.1,7.6-17.4,1.8-6.3,2.7-13.1,2.7-20.2s-2-19.3-6-27.8Z"/></svg>
    <div class="nl-in">
    <h2 class="t-title">La prochaine<br>danse</h2>
    <p class="t-sub">t’attend dans ta boîte mail</p>
    <div class="nl-form"><div data-newsletter="origin-swing"></div></div>
    <ul class="nl-dates"><li data-jour="2027-02-05"><b>5 février</b>Soirée West Coast Swing</li><li data-jour="2027-03-13"><b>13 mars</b>Intensif et soirée 100 % WCS</li><li data-jour="2027-05-22"><b>22 mai</b>Soirée West Coast Swing</li></ul>
    </div>
  </div>
</section>
<script async src="https://app.dansemanager.fr/module.js"></script>

'''
NEWSLETTER_LONGUE = '''<!-- NEWSLETTER (module dansemanager : style et textes du formulaire se règlent dans Marketing > Contacts > Formulaire d’abonnement).
     « nl-longue » : l'écran reste fixe pendant l'ouverture. Dates : à tenir à jour ici ; une date passée disparaît seule. -->
<section class="nl nl-longue" id="newsletter" aria-label="S’abonner à la newsletter">
  <div class="nl-scene">
    <div class="nl-mur" aria-hidden="true"><div class="nl-clips"><video src="{{R}}media/v-s3.mp4?v=5" poster="{{R}}media/v-s3.jpg?v=5" muted loop playsinline preload="none"></video><video class="nl-couple" src="{{R}}media/v-s5.mp4?v=5" poster="{{R}}media/v-s5.jpg?v=5" muted loop playsinline preload="none"></video><video src="{{R}}media/v-s2.mp4?v=5" poster="{{R}}media/v-s2.jpg?v=5" muted loop playsinline preload="none"></video></div></div>
    <svg class="nl-par nl-g" viewBox="69.8 69.8 69.7 140" aria-hidden="true"><path d="M139.5,197.9c-3.7-.7-7.1-1.9-10.2-3.8-5-3-9.2-7.2-12.6-12.5-3.4-5.3-5.9-11.6-7.6-18.9-1.7-7.3-2.6-15.3-2.6-24s.9-16.4,2.6-23.4c1.7-7.1,4.3-13.2,7.6-18.3,3.4-5.1,7.6-9.1,12.6-11.9,3.1-1.8,6.5-2.9,10.2-3.6v-11.7c-8.2.6-15.9,2.2-23.2,4.8-9.4,3.4-17.6,8.1-24.4,14.2-6.9,6.1-12.3,13.4-16.2,21.9-3.9,8.5-5.9,17.9-5.9,28.1s2,20,5.9,28.7c3.9,8.7,9.4,16.2,16.2,22.5,6.9,6.3,15,11.2,24.4,14.8,7.3,2.7,15,4.4,23.2,5v-11.8Z"/></svg>
    <svg class="nl-par nl-d" viewBox="172.6 69.7 69.6 139.9" aria-hidden="true"><path d="M236.3,110.6c-4-8.4-9.4-15.7-16.3-21.8-6.9-6.1-15.1-10.8-24.4-14.3-7.2-2.6-14.9-4.2-23-4.8v11.8c3.6.7,7,1.8,10,3.5,5,2.8,9.2,6.8,12.6,11.9,3.4,5.1,5.9,11.2,7.7,18.3,1.8,7.1,2.6,14.9,2.6,23.4s-.9,16.7-2.6,24c-1.8,7.3-4.3,13.6-7.7,18.9-3.4,5.3-7.6,9.5-12.6,12.5-3.1,1.8-6.4,3-10,3.8v11.8c4.6-.4,9.1-1,13.4-2,6.6-1.6,12.8-3.8,18.5-6.7,5.7-2.9,10.9-6.5,15.5-10.6,4.6-4.2,8.6-8.9,11.9-14.2,3.3-5.3,5.9-11.1,7.6-17.4,1.8-6.3,2.7-13.1,2.7-20.2s-2-19.3-6-27.8Z"/></svg>
    <div class="nl-in">
    <h2 class="t-title">La prochaine<br>danse</h2>
    <p class="t-sub">t’attend dans ta boîte mail</p>
    <div class="nl-form"><div data-newsletter="origin-swing"></div></div>
    </div>
  </div>
</section>
<script async src="https://app.dansemanager.fr/module.js"></script>

'''

# Articles qui portent le formulaire (les autres : seulement la liste du blog)
NEWSLETTER_ARTICLES = {'debuter-la-danse-swing/premier-cours-danse-swing-a-quoi-s-attendre/'}

def cta(lead='Inscriptions aux cours de danse swing à Saint-Priest, saison 2026-2027.'):
    return f'''<section class="cta" id="cta">
  <div class="cta-carte">
  <video class="cta-film inview" src="{{{{R}}}}media/on-danse.mp4?v=1" poster="{{{{R}}}}media/on-danse.jpg?v=1" muted loop playsinline preload="none" aria-hidden="true"></video>
  <div class="cta-txt">
    <h2 class="t-title">ON DANSE ?</h2>
    <p class="t-sub">inscriptions ouvertes</p>
    <p class="cta-lead">{lead}</p>
    <div class="cta-btns">
      <a class="btn btn-beige" href="{INSCR}" target="_blank" rel="noopener">Je m'inscris</a>
      <a class="btn btn-ghost" href="{{{{R}}}}contact/">Une question ?</a>
    </div>
  </div>
  </div>
</section>
'''

def write(path, body, lastmod='2026-12-18'):
    depth = path.count('/')
    R = '../' * depth
    H = R + 'index.html' if R else 'index.html'
    src = body.replace('{{HEADER}}', HEADER).replace('{{FOOTER}}', FOOTER)
    rep = {'HDCLS': '', 'LOGO': logo(), 'LOGO_FT': logo('logo-giant'), 'EMB': EMB, 'PL': PL, 'PR': PR}
    for k, v in rep.items(): src = src.replace('{{' + k + '}}', v)
    src = re.sub(r'\{\{LAB:([^}]+)\}\}', lambda m: lab(m.group(1)), src)
    src = src.replace('{{R}}', R).replace('{{H}}', H)
    src = src.replace(' data-soon', '')
    out = ROOT + path + 'index.html'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(src)
    PAGES.append((path, lastmod))
    left = src.count('{{')
    print(f'{path:70s} {len(src):7d} {"!! " + str(left) if left else ""}')

# ---------- pages de danse ----------
DANCE = {
 'lindy': dict(
   path='cours-de-danse/cours-de-lindy-hop-saint-priest-lyon/', src='https://originswing.fr/cours-de-danse/cours-de-lindy-hop-saint-priest-lyon/',
   title='Cours de Lindy Hop Saint-Priest - Lyon | Origin Swing',
   desc="Découvrez la magie du Lindy Hop à Saint-Priest, près de Lyon ! Cours débutant et inter/avancé avec Alexandra & Fred, dans une ambiance joyeuse et bienveillante.",
   name='Lindy Hop', h1='Cours de Lindy Hop à Saint-Priest - Lyon', lao='LINDY HOP', sub='le swing originel', video='d-lindy',
   h2='Les cours de Lindy Hop à Saint-Priest (69)', intro_key='Les cours de lindy hop', what='Qu', lyon='Le Lindy Hop et Lyon',
   tags=['Jazz', 'Swing', 'Big bands', 'Années 30-40', 'Électro swing'],
   facts=[('2', "niveaux, débutant<br>et inter/avancé"), ('2', 'cours le mercredi<br>soir, 1 h chacun'), ('2', 'professeurs,<br>Alexandra & Fred'), ('15', 'minutes de Lyon<br>Part-Dieu')],
   levels=[('debutant', 'Débutant', '#E0EB71', '#083C15', "Apprendre les bases du Lindy Hop et du Boogie : construire de solides fondations, découvrir des mouvements variés et devenir autonome pour aller danser en soirée.", 'Aucun prérequis', 'Mercredi 19h15 · Alexandra &amp; Fred'),
           ('avance', 'Inter / Avancé', '#F6D0AC', '#5E1B2C', "Affiner ta technique, explorer des concepts avancés et enrichir ton répertoire avec des passes et variations complexes, en musique.", '2 ans de pratique et soirées régulières', 'Mercredi 21h15 · Alexandra &amp; Fred')],
   team=['alexandra', 'fred'], team_t='DEUX PROFS',
   faq=[("Faut-il un partenaire pour apprendre le Lindy Hop ?", "Non. La plupart des danseurs s'inscrivent seuls et on change de partenaire pendant le cours : c'est même comme ça qu'on progresse le plus vite."),
        ("Je n'ai jamais dansé, est-ce que je peux commencer ?", "Oui, le cours Débutant du mercredi à 19h15 est fait pour ça : aucun prérequis, on part des pas de base (rock step, triple step) jusqu'au swing out."),
        ("Combien coûtent les cours de Lindy Hop ?", "290 € la saison pour 1 cours par semaine, 405 € pour 2 cours, 550 € en pass illimité, plus 15 € d'adhésion. -10 % en couple, paiement en 3 fois sans frais, chèques vacances acceptés."),
        ("Quelle tenue pour un cours de Lindy Hop ?", "Une tenue confortable et des chaussures à semelle lisse (tennis en toile ou en cuir). Évite les baskets de running qui accrochent au sol.")],
   posts=[('lindy-hop/lindy-hop-lyon-debutant/', 'Guide', 'Lindy Hop à Lyon : par où commencer quand on n’a jamais dansé', 5),
          ('lindy-hop/histoire-lindy-hop-savoy-ballroom-saint-priest/', 'Histoire', 'L’histoire du Lindy Hop : du Savoy Ballroom à Saint-Priest', 11),
          ('culture-swing/frankie-manning-pionnier-lindy-hop/', 'Culture', 'Frankie Manning : le légendaire pionnier du Lindy Hop', 12)]),
 'boogie': dict(
   path='cours-de-danse/cours-de-boogie-a-saint-priest-lyon/', src='https://originswing.fr/cours-de-danse/cours-de-boogie-a-saint-priest-lyon/',
   title='Cours de Boogie à Saint-Priest - Lyon | Origin Swing',
   desc="Découvrez les cours de Boogie à Saint-Priest, près de Lyon, avec Origin Swing. Une danse rock vintage, fun et dynamique, accessible à tous.",
   name='Boogie', h1='Cours de Boogie à Saint-Priest - Lyon', lao='BOOGIE', sub='rock, rythme et blues', video='d-boogie',
   h2='Découvrez les cours de Boogie à Saint-Priest (69)', intro_key='Decouvrez les cours de BOOGIE', what='Qu', lyon='Le Boogie et Lyon',
   tags=['Boogie-woogie', 'Rock', 'Rhythm and blues', 'Swing', 'Années 40-50'],
   facts=[('2', "niveaux, débutant<br>et inter/avancé"), ('2', 'cours le mercredi<br>soir, avec le Lindy'), ('2', 'professeurs,<br>Alexandra & Fred'), ('15', 'minutes de Lyon<br>Part-Dieu')],
   levels=None, team=['alexandra', 'fred'], team_t='DEUX PROFS',
   faq=[("Boogie ou Lindy Hop, quelle différence ?", "Ce sont deux danses swing cousines. Le Boogie se danse sur des musiques plus rapides, rock et boogie-woogie, avec un jeu de jambes vif. Chez Origin Swing, les deux s'apprennent dans le même cours, le mercredi."),
        ("Je n'ai jamais dansé, est-ce que je peux commencer ?", "Oui, le cours Débutant du mercredi à 19h15 ne demande aucun prérequis."),
        ("Faut-il venir en couple ?", "Non, on change de partenaire pendant le cours. Venir en couple donne droit à -10 % sur l'inscription."),
        ("Combien coûtent les cours de Boogie ?", "290 € la saison pour 1 cours par semaine, 405 € pour 2 cours, 550 € en pass illimité, plus 15 € d'adhésion.")],
   posts=[('boogie-woogie/boogie-woogie-danse-debuter-lyon/', 'Guide', 'Boogie Woogie : la danse qui donne la pêche (et comment s’y mettre à Lyon)', 4),
          ('debuter-la-danse-swing/premier-cours-danse-swing-a-quoi-s-attendre/', 'Débuter', 'Premier cours de danse swing : à quoi t’attendre concrètement', 9),
          ('debuter-la-danse-swing/faut-il-venir-en-couple-debuter-danse-swing/', 'Débuter', 'Faut-il venir en couple pour débuter la danse swing ?', 14)]),
 'solo': dict(
   path='cours-de-danse/solo-jazz-saint-priest/', src='https://originswing.fr/cours-de-danse/solo-jazz-saint-priest/',
   title='Cours de Solo Jazz à Saint-Priest - Lyon | Origin Swing',
   desc="Cours de Solo Jazz à Saint-Priest : améliore ton style, ton groove et ta musicalité à travers des routines swing, des variations rythmiques et de l'improvisation.",
   name='Solo Jazz', h1='Cours de Solo Jazz à Saint-Priest - Lyon', lao='SOLO JAZZ', sub='sans partenaire', video='d-solo',
   h2='Découvrez les cours de Solo Jazz à Saint-Priest (69)', intro_key='Decouvrez les cours de SOLO JAZZ', what='Qu', lyon='Le Solo Jazz et Lyon',
   tags=['Charleston', 'Jazz steps', 'Swing', 'Blues', 'Improvisation'],
   facts=[('1', "cours tous niveaux,<br>sans partenaire"), ('1', 'heure le mercredi<br>à 20h15'), ('1', 'professeur,<br>Fred'), ('15', 'minutes de Lyon<br>Part-Dieu')],
   levels=[('coaching', 'Tous niveaux', '#1D54A0', '#F8EFDA', "Explore l'énergie du swing en solo ! Apprends à bouger librement, à développer ton style et à vibrer au rythme du jazz, quels que soient ton niveau et ton expérience.", "Aucune expérience nécessaire : motivation, curiosité et envie de bouger suffisent", 'Mercredi 20h15 · Fred')],
   team=['fred'], team_t='UN PROF', team_s='passionné et compétiteur',
   faq=[("Faut-il un partenaire pour le Solo Jazz ?", "Non, c'est tout l'intérêt : le Solo Jazz se danse seul·e, en ligne ou en cercle, et s'intègre ensuite dans les danses à deux."),
        ("Le Solo Jazz est-il ouvert aux débutants ?", "Oui, le cours du mercredi à 20h15 est tous niveaux, aucune expérience n'est nécessaire."),
        ("Le Solo Jazz aide-t-il pour le Lindy Hop ?", "Beaucoup : musicalité, jeu de jambes, style et équilibre progressent très vite, et se retrouvent dans le Lindy Hop et le Boogie."),
        ("Combien coûtent les cours de Solo Jazz ?", "290 € la saison pour 1 cours par semaine, ou +115 € en cours supplémentaire si tu suis déjà une autre danse. Pass illimité à 550 €.")],
   posts=[('solo-jazz/solo-jazz-5-pas-vintage-soiree-swing/', 'Pas de danse', 'Solo Jazz : 5 pas vintage pour briller en soirée swing', 6),
          ('culture-swing/frankie-manning-pionnier-lindy-hop/', 'Culture', 'Frankie Manning : le légendaire pionnier du Lindy Hop', 12),
          ('debuter-la-danse-swing/premier-cours-danse-swing-a-quoi-s-attendre/', 'Débuter', 'Premier cours de danse swing : à quoi t’attendre concrètement', 9)]),
}
DANCE['boogie']['levels'] = DANCE['lindy']['levels']


ADS = {'wcs': ['ad-wcs', 'ad-wcs2'], 'lindy': ['ad-lindy'], 'boogie': ['ad-lindy'], 'solo': ['ad-lindy'], 'all': ['ad-wcs', 'ad-wcs2', 'ad-lindy']}
def ad_vid(v, cls=''):
    return (f'<figure class="adv{cls}"><video data-src="{{{{R}}}}media/{v}.mp4?v=5" poster="{{{{R}}}}media/{v}.jpg?v=5" muted loop playsinline preload="none"></video>'
            f'<button type="button" class="adv-snd" aria-pressed="false" aria-label="Activer le son"><i></i><span>Son</span></button></figure>')
def ad_section(k, title='EN VIDEO', sub="l'ambiance des cours"):
    vids = ADS.get(k, [])
    if not vids: return ''
    figs = ''.join(ad_vid(v, ' adv-tall' if v == 'ad-wcs' else '') for v in vids)
    return f'''<section class="sec ad-sec">
  <div class="wrap ad-wrap ad-n{len(vids)}">
    <header class="sec-hd">
      {{{{LAB:En vidéo}}}}
      <h2 class="t-title rv">{title}</h2>
      <p class="t-sub rv">{sub}</p>
      <p class="sec-lead rv">Tournées pendant nos cours à Saint-Priest et au Grand Hôtel-Dieu : des débutants, des profs, et beaucoup de sourires. Active le son pour la musique.</p>
      <p class="rv"><a class="btn btn-blue" href="#niveaux">Trouver mon cours</a></p>
    </header>
    <div class="ad-vids">{figs}</div>
  </div>
</section>
'''

def dance_page(k):
    d = DANCE[k]
    bl = blocks(d['src'])
    intro = [b for b in section(bl, d['intro_key']) if b[0] in ('p',) and len(b[1]) > 60][:3]
    what = section(bl, d['what'])
    lyon = section(bl, d['lyon'])
    hours = section(bl, 'Horaires et inscriptions')
    lead = clean(next(b[1] for b in bl if b[0] == 'p' and b[1].startswith('Bienvenue')))
    lead = re.sub(r'<[^>]+>', '', lead)
    url = SITE + d['path']
    cr = [('Cours de danse', 'cours-de-danse/'), (d['name'], '')]
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS,
        {"@type": "Course", "name": d['h1'], "description": d['desc'], "provider": {"@id": "https://originswing.fr/#ecole"}, "inLanguage": "fr", "url": url},
        bc_ld([('Cours de danse', 'cours-de-danse/'), (d['name'], d['path'])]),
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faq']]}]})
    lv = '\n'.join(f'''<li class="lvl" style="--bg:{bg};--ink:{ink}">
  <span class="lvl-i">0{i+1}</span>
  <img class="lvl-logo" src="{{{{R}}}}img/os-logo-imbrique-{'beige' if key == 'coaching' and bg == '#1D54A0' else 'couleur-' + key + '-1'}.svg" alt="" loading="lazy">
  <h3 class="t-h2">{n}</h3>
  <p>{desc}</p>
  <p class="lvl-pre">{pre}</p>
  <p class="lvl-when">{when}</p>
</li>''' for i, (key, n, bg, ink, desc, pre, when) in enumerate(d['levels']))
    nlv = len(d['levels'])
    lv_title = {1: 'TOUS NIVEAUX', 2: '2 NIVEAUX'}[nlv]
    facts = '\n'.join(f'<li><b data-count="{n}">{n}</b><span>{t}</span></li>' for n, t in d['facts'])
    tags = ''.join(f'<li>{esc(t)}</li>' for t in d['tags'])
    posts = '\n'.join(f'<a class="post" href="{{{{R}}}}{p}"><img src="{{{{R}}}}img/pose{im}.webp" alt=""><span><small>{c}</small>{esc(t)}</span></a>' for p, c, t, im in d['posts'])
    body = head(d['title'], d['desc'], d['path'], '', ldj, url.replace(d['path'], '') + f"media/{d['video']}.jpg", 'page-dance') + f'''
<section class="hero hero-page" id="top">
  <div class="hero-media" id="heroMedia">
    <video src="{{{{R}}}}media/{d['video'].replace('d-','h-')}.mp4?v=5" poster="{{{{R}}}}media/{d['video'].replace('d-','h-')}.jpg?v=5" autoplay muted loop playsinline></video>
  </div>
  <div class="hero-txt">
    {crumbs(cr)}
    <h1><span class="hero-kicker">{d['h1']}</span><span class="t-title hero-title"><span class="ln"><span>{d['lao']}</span></span></span></h1>
    <p class="t-sub hero-sub">{d['sub']}</p>
    <p class="hero-lead">{lead}</p>
    <div class="hero-cta">
      <a class="btn btn-beige" href="{INSCR}" target="_blank" rel="noopener">Je m'inscris</a>
      <a class="btn btn-ghost" href="#niveaux">Voir les cours</a>
    </div>
  </div>
</section>

<section class="facts" aria-label="L'essentiel">
  <ul class="wrap facts-in">
{facts}
  </ul>
</section>

<section class="sec intro-dance">
  <div class="wrap split">
    <header class="sec-hd">
      {{{{LAB:La danse}}}}
      <h2 class="t-title rv">{d['lao']}</h2>
      <p class="t-sub rv">trust the beat</p>
    </header>
    <div class="split-txt rv">
      <h2 class="t-h2">{d['h2']}</h2>
      {''.join(f'<p>{clean(b[1])}</p>' for b in intro)}
      <ul class="tags tags-blue">{tags}</ul>
    </div>
  </div>
</section>
{ad_section(k)}

<section class="sec levels" id="niveaux">
  <div class="wrap">
    <header class="sec-hd">
      {{{{LAB:Saison 2026-2027}}}}
      <h2 class="t-title rv">{lv_title}</h2>
      <p class="t-sub rv">cours hebdomadaires</p>
      <p class="sec-lead rv">Les cours ont lieu chaque mercredi soir à Saint-Priest. Vous hésitez sur votre niveau ? Les profs vous orientent vers le groupe qui vous correspond.</p>
    </header>
    <ul class="lvl-list lvl-list-wcs lvl-n{nlv}">
{lv}
    </ul>
    <div class="lvl-cta">
      <a class="btn btn-blue" href="{INSCR}" target="_blank" rel="noopener">Choisir mon cours</a>
      <a class="link" href="{{{{H}}}}#planning">Tout le planning <i>→</i></a>
    </div>
  </div>
</section>

<section class="sec team" id="profs">
  <div class="wrap">
    <header class="sec-hd">
      {{{{LAB:Les professeurs}}}}
      <h2 class="t-title rv">{d['team_t']}</h2>
      <p class="t-sub rv">{d.get('team_s', 'passionnés et compétiteurs')}</p>
    </header>
    <ul class="team-grid team-grid-3">
{team(d['team'])}
    </ul>
  </div>
</section>

<section class="sec where">
  <div class="wrap">
    <header class="sec-hd">
      {{{{LAB:À 15 minutes de Lyon}}}}
      <h2 class="t-title rv">VENIR DANSER</h2>
      <p class="t-sub rv">où danser à lyon</p>
    </header>
    <h2 class="t-h2 where-h">Où danser le {d['name']} à Lyon ?</h2>
    <ol class="where-list">
      <li class="rv-up"><span class="step-n">01</span><h3 class="t-h2">Où nous trouver</h3><p>Origin Swing<br>4 rue des Alouettes<br>69800 Saint-Priest, Métropole de Lyon</p></li>
      <li class="rv-up"><span class="step-n">02</span><h3 class="t-h2">Comment venir</h3><p>15 min depuis Lyon Part-Dieu en voiture (A43)<br>20 min en TCL (tram T2 + bus)<br>Parking privé gratuit, 150 places</p></li>
      <li class="rv-up"><span class="step-n">03</span><h3 class="t-h2">Nos locaux</h3><p>300 m² de salles dédiées<br>Deux salles équipées<br>Vestiaires, douches et espace détente</p></li>
    </ol>
  </div>
</section>

<section class="sec infos" id="faq">
  <div class="wrap infos-in">
    <header class="sec-hd">
      {{{{LAB:FAQ}}}}
      <h2 class="t-title rv">VOS QUESTIONS</h2>
      <p class="t-sub rv">{d['name'].lower()} à lyon</p>
      <h2 class="t-h2 sr">FAQ : {d['name']} à Lyon</h2>
    </header>
    <div class="faq">
{faq_html(d['faq'])}
    </div>
  </div>
</section>

<section class="sec learn">
  <div class="wrap learn-in">
    <article class="learn-txt">
      <h2 class="t-h2">Qu'est-ce que le {d['name']} ?</h2>
      {''.join(f'<p>{clean(b[1])}</p>' for b in what if b[0] == 'p')}
      <h2 class="t-h2">{d['lyon']}</h2>
      {''.join(f'<p>{clean(b[1])}</p>' for b in lyon if b[0] == 'p')}
      <h2 class="t-h2">Horaires et inscriptions</h2>
      <p>Nos cours de {d['name']} à Saint-Priest ont lieu chaque semaine. Consultez le <a href="{{{{H}}}}#planning">planning des cours</a> pour connaître les horaires exacts et inscrivez-vous en ligne.</p>
    </article>
    <aside class="learn-side">
      <h2 class="t-h2">Pour aller plus loin</h2>
{posts}
    </aside>
  </div>
</section>
''' + cta(f"Inscriptions aux cours de {d['name']} à Saint-Priest, saison 2026-2027.") + TAIL
    write(d['path'], body)

# ---------- blog ----------
ARTS = [
 'west-coast-swing/west-coast-swing-a-lyon-le-guide-complet-pour-debuter-chez-origin-swing/',
 'lindy-hop/lindy-hop-lyon-debutant/',
 'boogie-woogie/boogie-woogie-danse-debuter-lyon/',
 'solo-jazz/solo-jazz-5-pas-vintage-soiree-swing/',
 'debuter-la-danse-swing/premier-cours-danse-swing-a-quoi-s-attendre/',
 'debuter-la-danse-swing/faut-il-venir-en-couple-debuter-danse-swing/',
 'lindy-hop/histoire-lindy-hop-savoy-ballroom-saint-priest/',
 'culture-swing/frankie-manning-pionnier-lindy-hop/',
 'vie-de-lecole/origin-swing-notre-vision-danse-swing-saint-priest/',
]
CATS = {'west-coast-swing': 'West Coast Swing', 'lindy-hop': 'Lindy Hop', 'boogie-woogie': 'Boogie Woogie', 'solo-jazz': 'Solo Jazz',
        'debuter-la-danse-swing': 'Conseils débutants', 'culture-swing': 'Culture & histoire du swing', 'vie-de-lecole': "Vie de l'école"}
AUDIT = {r['url'].replace(SITE, ''): r for r in json.load(open('/tmp/os/seo/audit.json'))}
MONTHS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

def raw(u): return open('/tmp/os/seo/pages/' + hashlib.md5(u.encode()).hexdigest() + '.html', errors='ignore').read()

META = {}
for p in ARTS:
    s = raw(SITE + p)
    pub = re.search(r'article:published_time" content="([^"]+)', s)
    mod = re.search(r'article:modified_time" content="([^"]+)', s)
    bl = blocks(SITE + p)
    img = next((b for b in bl if b[0] == 'img'), None)
    first_p = next((re.sub('<[^>]+>', '', b[1]) for b in bl if b[0] == 'p' and len(b[1]) > 80 and not b[1].startswith('par ')), '')
    META[p] = dict(title=AUDIT[p]['title'], desc=AUDIT[p]['desc'], h1=AUDIT[p]['h1'][0], pub=pub.group(1)[:10] if pub else '2026-05-18',
                   mod=mod.group(1)[:10] if mod else '2026-05-18', img=img, bl=bl, cat=p.split('/')[0], excerpt=first_p)

for _p in META:
    if META[_p]['h1'] == 'West Coast Swing a Lyon : le guide complet pour debuter chez Origin Swing':
        META[_p]['h1'] = 'West Coast Swing à Lyon : le guide complet pour débuter chez Origin Swing'

def fdate(iso):
    y, m, d = iso.split('-'); return f'{int(d)} {MONTHS[int(m) - 1]} {y}'

DANCE_OF = {'west-coast-swing': ('West Coast Swing', 'cours-de-danse/cours-west-coast-swing-saint-priest/', '#E0EB71', '#083C15'),
            'lindy-hop': ('Lindy Hop', 'cours-de-danse/cours-de-lindy-hop-saint-priest-lyon/', '#F6D0AC', '#5E1B2C'),
            'boogie-woogie': ('Boogie', 'cours-de-danse/cours-de-boogie-a-saint-priest-lyon/', '#DBF0DF', '#183229'),
            'solo-jazz': ('Solo Jazz', 'cours-de-danse/solo-jazz-saint-priest/', '#FF8D4E', '#66341D')}

def slug(t):
    import unicodedata
    t = unicodedata.normalize('NFKD', re.sub('<[^>]+>', '', html.unescape(t))).encode('ascii', 'ignore').decode().lower()
    return re.sub('[^a-z0-9]+', '-', t).strip('-')[:60]

def rtime(p):
    words = sum(len(re.sub('<[^>]+>', ' ', b[1]).split()) for b in META[p]['bl'] if b[0] in ('p', 'li', 'h2', 'h3', 'blockquote'))
    return max(2, round(words / 200))

def card(p, big=False):
    m = META[p]
    im = f'<img src="{local_media(m["img"][2])}" alt="{esc(m["img"][1])}" loading="lazy">' if m['img'] else f'<img class="pcard-pose" src="{{{{R}}}}img/pose{ARTS.index(p) % 15 + 1}.webp" alt="">'
    return f'''<li class="pcard{' pcard-big' if big else ''}"><a href="{{{{R}}}}{p}">
  <div class="pcard-img">{im}</div>
  <div class="pcard-body">
  <p class="pcard-meta"><span>{CATS[m["cat"]]}</span><time datetime="{m["pub"]}">{fdate(m["pub"])}</time><span>{rtime(p)} min</span></p>
  <h3 class="pcard-t">{esc(m["h1"])}</h3>
  <p class="pcard-x">{esc(m["desc"])}</p>
  {'<span class="pcard-go">Lire l’article →</span>' if big else ''}
  </div>
</a></li>'''

def inline_cta(cat):
    if cat in DANCE_OF:
        n, u, c, k = DANCE_OF[cat]
        t, x, href, lbl = f'Envie d’essayer le {n} ?', 'Cours chaque semaine à Saint-Priest, à 15 minutes de Lyon. Sans partenaire, sans expérience.', '{{R}}' + u, f'Voir les cours de {n}'
    else:
        c, k = '#E0EB71', '#083C15'
        t, x, href, lbl = 'Envie d’essayer ?', 'Quatre danses swing, des cours le mardi et le mercredi soir à Saint-Priest. Sans partenaire, sans expérience.', '{{R}}cours-de-danse/', 'Découvrir les cours'
    return f'''<aside class="art-cta" style="--c:{c};--k:{k}">
  <p class="art-cta-t">{t}</p><p class="art-cta-x">{x}</p>
  <p class="art-cta-b"><a class="btn" href="{href}">{lbl}</a><a class="art-cta-l" href="{{{{R}}}}cours-de-danse/#planning">Voir le planning</a></p>
</aside>'''

def article(p):
    m = META[p]
    bl = m['bl']
    out, skip = [], False
    for b in bl:
        if b[0] == 'p' and b[1].startswith('par <a'): continue
        if b[0] in ('h2', 'h1') and 'Articles connexes' in b[1]: skip = True; continue
        if skip and b[0] == 'h2': skip = False
        if not skip: out.append(b)
    first_img = out.index(m['img']) if m['img'] in out else -1
    if first_img >= 0: out.pop(first_img)
    cat = m['cat']
    cr = [('Blog', 'blog/'), (CATS[cat], f'category/{cat}/'), (m['h1'][:48] + ('…' if len(m['h1']) > 48 else ''), '')]
    og = SITE + local_media(m['img'][2]).replace('{{R}}', '') if m['img'] else None
    ldj = ld({"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": m['h1'], "description": m['desc'], "datePublished": m['pub'], "dateModified": m['mod'],
         "author": {"@type": "Person", "name": "Allan"}, "publisher": {"@id": "https://originswing.fr/#ecole"}, "mainEntityOfPage": SITE + p, **({"image": og} if og else {})},
        BUSINESS, bc_ld([('Blog', 'blog/'), (CATS[cat], f'category/{cat}/'), (m['h1'], p)])]})
    # corps : ancres sur les h2, sommaire, encart au milieu
    html_body = prose(out)
    toc, seen = [], set()
    def anchor(mo):
        t = mo.group(1); sid = slug(t) or 'partie'
        while sid in seen: sid += '-2'
        seen.add(sid); toc.append((sid, re.sub('<[^>]+>', '', t)))
        return f'<h2 class="t-h2" id="{sid}">{t}</h2>'
    html_body = re.sub(r'<h2 class="t-h2">(.*?)</h2>', anchor, html_body)
    if len(toc) >= 3:
        mid = toc[len(toc) // 2][0]
        html_body = html_body.replace(f'<h2 class="t-h2" id="{mid}">', inline_cta(cat) + f'\n<h2 class="t-h2" id="{mid}">', 1)
    toc_html = ''.join(f'<li><a href="#{i}">{esc(html.unescape(t))}</a></li>' for i, t in toc)
    cover = f'<figure class="art-cover"><img src="{local_media(m["img"][2])}" alt="{esc(m["img"][1])}" fetchpriority="high"></figure>' if m['img'] else f'<figure class="art-cover art-cover-pose"><img src="{{{{R}}}}img/pose{ARTS.index(p) % 15 + 1}.webp" alt=""></figure>'
    related = [q for q in ARTS if q != p and META[q]['cat'] == cat][:2]
    related += [q for q in ARTS if q != p and q not in related][:3 - len(related)]
    body = head(m['title'], m['desc'], p, '', ldj, og, 'page-prose page-article') + f'''
<div class="read-bar" aria-hidden="true"><span></span></div>
<section class="phero phero-art" id="top">
  <div class="wrap art-hero">
    <div class="art-hero-txt">
      {crumbs(cr)}
      <p class="art-meta"><a href="{{{{R}}}}category/{cat}/">{CATS[cat]}</a><span>·</span><time datetime="{m["pub"]}">{fdate(m["pub"])}</time><span>·</span><span>{rtime(p)} min de lecture</span></p>
      <h1 class="art-h1">{esc(m["h1"])}</h1>
      <p class="art-lead">{esc(m["desc"])}</p>
    </div>
    {cover}
  </div>
</section>
<section class="sec prose-sec">
  <div class="wrap art-layout">
    <aside class="art-side">
      {'<details class="toc" open><summary>Sommaire</summary><ol>' + toc_html + '</ol></details>' if toc else ''}
      <div class="art-share"><button type="button" class="chip" data-copy-url>Copier le lien</button></div>
    </aside>
    <article class="prose">
{html_body}
      <footer class="art-author">
        <img src="{{{{R}}}}img/pose3.webp" alt="" loading="lazy">
        <div><p class="art-author-n">Allan, Origin Swing</p><p>Professeur et fondateur de l’école de danse swing Origin Swing à Saint-Priest. On se voit sur la piste ?</p></div>
      </footer>
    </article>
  </div>
</section>
{NEWSLETTER if p in NEWSLETTER_ARTICLES else ''}<section class="sec related">
  <div class="wrap">
    <header class="sec-hd">{{{{LAB:À lire aussi}}}}<h2 class="t-title">CONTINUE</h2><p class="t-sub">l'exploration du swing</p></header>
    <ul class="pcards">
{''.join(card(q) for q in related)}
    </ul>
  </div>
</section>
''' + cta() + TAIL
    write(p, body, m['mod'])

def blog_index(cat=None):
    lst = [p for p in ARTS if not cat or META[p]['cat'] == cat]
    lst.sort(key=lambda p: META[p]['pub'], reverse=True)
    chips = '<a class="chip{}" href="{{{{R}}}}blog/">Tous les articles</a>'.format('' if cat else ' on') + ''.join(
        f'<a class="chip{" on" if c == cat else ""}" href="{{{{R}}}}category/{c}/">{n} <small>{sum(1 for q in ARTS if META[q]["cat"] == c)}</small></a>' for c, n in CATS.items())
    if cat:
        path, title = f'category/{cat}/', f'{CATS[cat]} : articles du blog | Origin Swing'
        desc = f"Tous les articles du blog Origin Swing sur le thème {CATS[cat]} : conseils, histoire et vie de l'école de danse swing à Saint-Priest, près de Lyon."
        hero = phero(f'Articles : {CATS[cat]}', 'LE BLOG', CATS[cat].lower(), [('Blog', 'blog/'), (CATS[cat], '')])
    else:
        path, title = 'blog/', "Blog danse swing : conseils, histoire, vie de l'école | Origin Swing"
        desc = "Le blog d'Origin Swing : conseils pour débuter la danse swing, histoire du Lindy Hop, West Coast Swing à Lyon et vie de l'école à Saint-Priest."
        hero = phero("Le blog d'Origin Swing", 'LE BLOG', 'trust the flow', [('Blog', '')], "Conseils pour débuter, histoire du swing, pas de danse et vie de l'école.")
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, {"@type": "Blog" if not cat else "CollectionPage", "name": title, "url": SITE + path}]})
    feat = '' if cat or not lst else f'<ul class="pcards pcards-feat">{card(lst[0], True)}</ul>'
    rest = lst if cat else lst[1:]
    start = [q for q in ARTS if META[q]['cat'] == 'debuter-la-danse-swing']
    starter = '' if cat else f'''<aside class="blog-start"><p class="blog-start-t">Tu débutes ?</p><p>Commence par ces deux articles : ce qui se passe à ton premier cours, et pourquoi tu n’as pas besoin de venir en couple.</p>
<p class="blog-start-l">{''.join(f'<a href="{{{{R}}}}{q}">{esc(META[q]["h1"])} →</a>' for q in start)}</p></aside>'''
    body = head(title, desc, path, '', ldj) + hero + f'''
<section class="sec blog-sec">
  <div class="wrap">
    <nav class="chips chips-scroll" aria-label="Catégories">{chips}</nav>
    {feat}
    {starter}
    <ul class="pcards">
{''.join(card(p) for p in rest)}
    </ul>
  </div>
</section>
''' + ('' if cat else NEWSLETTER) + cta() + TAIL
    write(path, body)

# ---------- pages de contenu ----------
def page_cours():
    bl = blocks(SITE + 'cours-de-danse/')
    bl = [b for b in bl if not (b[0] == 'h4' and 'Origin -' in b[1])]
    p = 'cours-de-danse/'
    # Texte SEO d'origine : intro visible + questions en accordéon
    intro, qa, cur = [], [], None
    for t in bl:
        if t[0] == 'h1': continue
        if t[0] in ('h2', 'h3', 'h4') and t[1].strip().endswith('?'):
            cur = [clean(t[1]), []]; qa.append(cur); continue
        if cur is None:
            if t[0] == 'p': intro.append(f'<p>{clean(t[1])}</p>')
            continue
        if t[0] == 'li': cur[1].append(('li', clean(t[1])))
        elif t[0] == 'p': cur[1].append(('p', clean(t[1])))
    def ans(items):
        out, ul = [], []
        for k, v in items:
            v = re.sub(r'^[\U0001F300-\U0001FAFF\u2600-\u27BF]\s*', '', v)
            if k == 'li': ul.append(f'<li>{v}</li>'); continue
            if ul: out.append('<ul>' + ''.join(ul) + '</ul>'); ul = []
            out.append(f'<p>{v}</p>')
        if ul: out.append('<ul>' + ''.join(ul) + '</ul>')
        return ''.join(out)
    faq = '\n'.join(f'<details><summary>{q}</summary><div class="faq-a">{ans(a)}</div></details>' for q, a in qa)
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": html.unescape(re.sub('<[^>]+>', '', q)), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub('<[^>]+>', ' ', ans(a))).strip()}} for q, a in qa]}
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, bc_ld([('Cours de danse', p)]), faq_ld]})
    R = '{{R}}'
    W = R + 'cours-de-danse/'
    cmp_rows = [
        ('Se danse', ['À deux', 'À deux', 'À deux', 'En solo']),
        ('Musique', ['Pop, R&amp;B, funk, blues', 'Jazz des années 30-40', 'Boogie-woogie, rock', 'Jazz, swing']),
        ('Ambiance', ['Fluide, élastique, improvisée', 'Rebondissante et joyeuse', 'Vive et ludique', 'Charleston et musicalité']),
        ('Niveaux', ['5 niveaux', 'Débutant, Inter / Avancé', 'Débutant, Inter / Avancé', 'Tous niveaux']),
        ('Jours', ['Mardi et mercredi', 'Mercredi', 'Mercredi', 'Mercredi']),
    ]
    dances = [('West Coast Swing', 'cours-west-coast-swing-saint-priest/', '#E0EB71', '#083C15'),
              ('Lindy Hop', 'cours-de-lindy-hop-saint-priest-lyon/', '#F6D0AC', '#5E1B2C'),
              ('Boogie', 'cours-de-boogie-a-saint-priest-lyon/', '#DBF0DF', '#183229'),
              ('Solo Jazz', 'solo-jazz-saint-priest/', '#FF8D4E', '#66341D')]
    thead = '<th scope="col"><span class="sr">Critère</span></th>' + ''.join(f'<th scope="col" style="--c:{c};--k:{k}"><a href="{W}{u}">{n}</a></th>' for n, u, c, k in dances)
    tbody = ''.join('<tr><th scope="row">' + lbl + '</th>' + ''.join(f'<td>{v}</td>' for v in vals) + '</tr>' for lbl, vals in cmp_rows)
    tfoot = '<tr><th scope="row"></th>' + ''.join(f'<td><a class="link" href="{W}{u}">Voir le cours <i>→</i></a></td>' for n, u, c, k in dances) + '</tr>'
    plan = re.search(r'<!-- PLANNING -->(.*?</section>)', open('index.src.html').read(), re.S).group(1)
    plan = plan.replace('{{LAB:Planning}}', lab('Planning'))
    steps = re.search(r'<!-- PREMIER COURS -->(.*?</section>)', open('index.src.html').read(), re.S).group(1)
    steps = steps.replace('{{LAB:Premier cours}}', lab('Premier cours')).replace('{{R}}', R)
    hero = phero('Les cours de danse swing', 'QUATRE DANSES', 'une seule énergie', [('Cours de danse', '')],
        'West Coast Swing, Lindy Hop, Boogie et Solo Jazz : des cours chaque semaine à Saint-Priest, à 15 minutes de Lyon.')
    facts = f'''<div class="cfacts wrap">
  <ul class="cfacts-list">
    <li><b>4</b><span>danses swing</span></li>
    <li><b>11</b><span>cours par semaine</span></li>
    <li><b>2</b><span>soirs : mardi et mercredi</span></li>
    <li><b>290 €</b><span>la saison, 1 cours / semaine</span></li>
  </ul>
</div>
<nav class="subnav" aria-label="Sur cette page"><div class="wrap subnav-in">
  <a href="#danses">Les danses</a><a href="#choisir">Quelle danse ?</a><a href="#planning">Planning</a><a href="#premier-cours">Premier cours</a><a href="#questions">Questions</a>
  <a class="subnav-cta" href="{INSCR}" target="_blank" rel="noopener">S'inscrire</a>
</div></nav>'''
    body = head('Cours de danse swing à Saint-Priest | Origin Swing', AUDIT[p]['desc'], p, '', ldj) + hero + facts + f'''
<section class="sec dances dances-page" id="danses">
  <div class="wrap">
    <div class="dance-grid">
{B['dances']().replace('{{{{R}}}}', '{{R}}')}
    </div>
  </div>
</section>
{ad_section('all', 'EN VIDEO', 'trois minutes de swing').replace('href="#niveaux"', 'href="#planning"').replace('Trouver mon cours', 'Voir le planning')}
<section class="sec choose" id="choisir">
  <div class="wrap">
    <header class="sec-hd">
      {lab('Comparer')}
      <h2 class="t-title rv">QUELLE DANSE</h2>
      <p class="t-sub rv">est faite pour toi ?</p>
      <p class="sec-lead rv">Pas besoin de venir avec un partenaire : on change régulièrement pendant le cours. Et rien n'empêche d'en essayer plusieurs.</p>
    </header>
    <p class="cmp-hint">Glisse pour comparer les 4 danses →</p>
    <div class="cmp-wrap"><table class="cmp"><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody><tfoot>{tfoot}</tfoot></table></div>
  </div>
</section>
{plan}
{steps}
<section class="sec faq-sec" id="questions">
  <div class="wrap faq-grid">
    <header class="sec-hd">
      {lab('Questions')}
      <h2 class="t-title rv">LA DANSE SWING</h2>
      <p class="t-sub rv">en quelques mots</p>
      <div class="faq-intro">{''.join(intro)}</div>
    </header>
    <div class="faq">{faq}</div>
  </div>
</section>
''' + NEWSLETTER + cta() + TAIL
    write(p, body)

def page_tarifs():
    p = 'tarifs/'
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, bc_ld([('Tarifs', p)]),
        {"@type": "OfferCatalog", "name": "Tarifs saison 2026-2027", "itemListElement": [
            {"@type": "Offer", "name": "1 cours par semaine", "price": "290", "priceCurrency": "EUR"},
            {"@type": "Offer", "name": "Cours supplémentaire", "price": "115", "priceCurrency": "EUR"},
            {"@type": "Offer", "name": "Pass illimité", "price": "550", "priceCurrency": "EUR"}]}]})
    body = head('Tarifs des cours de danse swing à Saint-Priest | Origin Swing',
                "Tarifs saison 2026-2027 : 290 € pour 1 cours par semaine, +115 € par cours supplémentaire, pass illimité à 550 €. -10 % en couple, paiement en 3 fois, chèques vacances.", p, '', ldj) + phero(
        'Les tarifs', 'UNE SAISON', 'trois formules', [('Tarifs', '')], 'Saison 2026-2027, de septembre à juin. Toutes les danses, tous les niveaux.') + f'''
<section class="sec prices">
  <div class="wrap">
    <ul class="price-list">
      <li class="price rv-up"><h2 class="t-h2">1 cours par semaine</h2><p class="price-v"><b data-count="290">290</b> €<small>la saison</small></p><p>Une danse, un niveau, toute l'année.</p><a class="btn btn-blue" href="{INSCR}" target="_blank" rel="noopener">M'inscrire</a></li>
      <li class="price rv-up"><h2 class="t-h2">Cours supplémentaire</h2><p class="price-v">+<b data-count="115">115</b> €<small>par cours</small></p><p>Deux danses, ou deux cours dans la même danse : 405 € pour 2 cours par semaine.</p><a class="btn btn-blue" href="{INSCR}" target="_blank" rel="noopener">M'inscrire</a></li>
      <li class="price price-hl rv-up"><h2 class="t-h2">Pass illimité</h2><p class="price-v"><b data-count="550">550</b> €<small>la saison</small></p><p>Tous les cours accessibles à ton niveau, dans toutes les danses.</p><a class="btn btn-beige" href="{INSCR}" target="_blank" rel="noopener">M'inscrire</a></li>
    </ul>
    <ul class="price-notes"><li>+ 15 € d'adhésion à l'association</li><li>− 10 % pour une inscription en couple</li><li>Paiement jusqu'à 3 fois sans frais</li><li>Chèques vacances acceptés</li></ul>
    <p class="price-more">Envie d'un suivi personnalisé ? Découvrez les <a href="{{{{R}}}}cours-particulier/">cours particuliers</a>.</p>
  </div>
</section>
''' + NEWSLETTER + cta() + TAIL
    write(p, body)

def page_simple(p, title, desc, h1, lao, sub, lead, src_url, filt=None, extra='', crname=None):
    bl = blocks(src_url)
    if filt: bl = filt(bl)
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, bc_ld([(crname or h1, p)])]})
    body = head(title, desc, p, '', ldj) + phero(h1, lao, sub, [(crname or h1, '')], lead) + f'''
<section class="sec prose-sec">
  <div class="wrap"><article class="prose">
{prose(bl)}
  </article>{extra}</div>
</section>
''' + cta() + TAIL
    write(p, body)

def page_contact():
    p = 'contact/'
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, bc_ld([('Contact', p)]), {"@type": "ContactPage", "url": SITE + p}]})
    maps = 'https://www.google.com/maps/dir//Origin+Swing+-+%C3%89cole+de+danse,+4+Rue+des+Alouettes,+69800+Saint-Priest'
    body = head('Contact : école de danse Origin Swing à Saint-Priest', "Une question sur les cours de danse swing, les tarifs ou la location de salle ? Contactez Origin Swing : contact@originswing.fr, 07 63 41 88 03, 4 rue des Alouettes à Saint-Priest.", p, '', ldj) + phero(
        'Contactez-nous', 'ON SE PARLE ?', 'une question', [('Contact', '')], "Cours, tarifs, cours d'essai ou location de salle : écrivez-nous, on répond vite.") + f'''
<section class="sec form-sec" id="formulaire">
  <div class="wrap form-wrap">
    <div class="form-intro rv-up">
      {{{{LAB:Formulaire}}}}
      <h2 class="t-title">UN MESSAGE&nbsp;?</h2>
      <p class="t-sub">on vous répond vite</p>
      <p class="form-lead">Choisissez le sujet de votre demande, on vous répond par mail sous 48 h, souvent bien plus vite.</p>
      <ul class="form-points"><li>Cours d'essai et inscriptions</li><li>Cours particuliers sur rendez-vous</li><li>Location de salle pour vos répétitions ou événements</li></ul>
    </div>
    <form class="cform rv-up" id="cform" novalidate data-endpoint="https://originswing-contact.athivoz.workers.dev">
      <fieldset class="cf-types">
        <legend>Votre demande</legend>
        <label><input type="radio" name="type" value="cours" checked><span><b>Renseignements</b><small>sur les cours</small></span></label>
        <label><input type="radio" name="type" value="particulier"><span><b>Cours particulier</b><small>sur rendez-vous</small></span></label>
        <label><input type="radio" name="type" value="salle"><span><b>Location de salle</b><small>répétition, événement</small></span></label>
      </fieldset>
      <div class="cf-grid">
        <label class="cf-f"><span>Nom et prénom *</span><input name="nom" autocomplete="name" required></label>
        <label class="cf-f"><span>E-mail *</span><input name="email" type="email" autocomplete="email" required></label>
        <label class="cf-f"><span>Téléphone</span><input name="tel" type="tel" autocomplete="tel"></label>
        <label class="cf-f" data-for="cours particulier"><span>Danse</span><select name="danse"><option value="">Je ne sais pas encore</option><option>West Coast Swing</option><option>Lindy Hop</option><option>Boogie</option><option>Solo Jazz</option></select></label>
        <label class="cf-f" data-for="cours"><span>Niveau</span><select name="niveau"><option value="">Je débute</option><option>J'ai déjà dansé un peu</option><option>Intermédiaire</option><option>Avancé</option></select></label>
        <label class="cf-f" data-for="particulier salle" hidden><span>Date souhaitée</span><input name="date" placeholder="ex. un samedi de mars"></label>
        <label class="cf-f" data-for="particulier" hidden><span>Disponibilités</span><input name="creneau" placeholder="ex. en semaine après 18h"></label>
        <label class="cf-f" data-for="salle" hidden><span>Horaires et durée</span><input name="creneau" placeholder="ex. 14h-18h"></label>
        <label class="cf-f" data-for="salle" hidden><span>Nombre de personnes</span><input name="personnes" inputmode="numeric"></label>
        <label class="cf-f cf-wide" data-for="salle" hidden><span>Type d'activité</span><input name="evenement" placeholder="répétition, cours, stage, anniversaire…"></label>
        <label class="cf-f cf-wide"><span>Message *</span><textarea name="message" rows="5" required placeholder="Dites-nous tout…"></textarea></label>
        <label class="cf-hp" aria-hidden="true">Site <input name="site" tabindex="-1" autocomplete="off"></label>
      </div>
      <p class="cf-legal">Vos informations servent uniquement à répondre à votre demande. Voir les <a href="{{{{R}}}}mentions-legales/">mentions légales</a>.</p>
      <div class="cf-foot"><button class="btn btn-blue cf-send" type="submit">Envoyer ma demande <i>→</i></button><p class="cf-msg" role="status" aria-live="polite"></p></div>
    </form>
  </div>
</section>
<section class="sec contact-sec">
  <div class="wrap contact-grid">
    <a class="ccard rv-up" href="mailto:contact@originswing.fr"><span class="step-n">01</span><h2 class="t-h2">Par mail</h2><p>contact@originswing.fr</p></a>
    <a class="ccard rv-up" href="tel:+33763418803"><span class="step-n">02</span><h2 class="t-h2">Par téléphone</h2><p>07 63 41 88 03</p></a>
    <a class="ccard rv-up" href="{maps}" target="_blank" rel="noopener"><span class="step-n">03</span><h2 class="t-h2">Adresse</h2><p>Origin Swing, au club EDIFICE Sport<br>4 rue des Alouettes, 69800 Saint-Priest<br><u>Itinéraire</u></p></a>
    <a class="ccard rv-up" href="https://app.dansemanager.fr/espace/origin-swing" target="_blank" rel="noopener"><span class="step-n">04</span><h2 class="t-h2">Déjà inscrit·e ?</h2><p>Planning, paiements et documents dans votre espace élève.</p></a>
  </div>
  <div class="wrap"><article class="prose prose-small">
    <h2 class="t-h2">Accès</h2>
    <p>15 minutes depuis Lyon Part-Dieu en voiture par l'A43, 20 minutes en transports en commun (tram T2 puis bus). Parking privé gratuit de 150 places sur place.</p>
    <p>Siège social de l'association Origin Swing : 50 route de Lyon, 69800 Saint-Priest.</p>
  </article></div>
</section>
''' + TAIL
    write(p, body)

# Une date qui n'est pas une soirée ordinaire : son titre, son nom pour les moteurs de recherche. Pas de prix annoncé.
SPECIALES = {'2027-03-13': ('INTENSIF WCS + SOIREE 100 % WCS', 'Intensif WCS et soirée 100 % WCS Origin Swing')}
SOIREES = [('2026-12-18', '21h00'), ('2027-02-05', '21h00'), ('2027-03-13', ''), ('2027-05-22', '')]
JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
def agenda():
    import datetime
    MO = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']
    VIDS = ['v-s3', 'v-s1', 'v-s4', 'v-s5', 'v-s2']
    DUOS = [('#E0EB71', '#083C15'), ('#F6D0AC', '#5E1B2C'), ('#FF8D4E', '#66341D'), ('#DBF0DF', '#183229')]
    feats, cards, evs = [], [], []
    for i, (iso, h) in enumerate(SOIREES):
        d = datetime.date.fromisoformat(iso)
        url = f'https://swinglyon.fr/soirees/origin-swing-{iso}/'
        jour = f"{JOURS[d.weekday()].capitalize()} {d.day} {MONTHS[d.month - 1]} {d.year}"
        heure = 'dès ' + h if h else 'horaire à venir'
        titre, nom = SPECIALES.get(iso, ('SOIREE WEST COAST SWING', 'Soirée West Coast Swing Origin Swing'))
        payant = iso not in SPECIALES
        v = VIDS[i % len(VIDS)]
        hid = '' if i == 0 else ' hidden'
        feats.append(f'''<article class="evf" data-date="{iso}" data-h="{h}"{hid}>
  <div class="evf-media"><video src="{{{{R}}}}media/{v}.mp4?v=5" poster="{{{{R}}}}media/{v}.jpg?v=5" autoplay muted loop playsinline aria-hidden="true"></video><span class="evf-badge"><b>{d.day:02d}</b>{MO[d.month - 1]}</span></div>
  <div class="evf-body">
    <p class="evf-lab">{{{{PL}}}}<span>Prochaine soirée</span>{{{{PR}}}}</p>
    <p class="evf-when" data-when>{jour}</p>
    <h3 class="evf-t">{titre}</h3>
    <p class="evf-sub">on danse jusqu'au bout de la nuit</p>
    <dl class="evf-info">
      <div><dt>Date</dt><dd>{jour}</dd></div>
      <div><dt>Horaire</dt><dd>{heure}</dd></div>
      <div><dt>Entrée</dt><dd>{'5 €, ' if payant else ''}ouvert à tous</dd></div>
      <div><dt>Lieu</dt><dd>4 rue des Alouettes, Saint-Priest</dd></div>
    </dl>
    <div class="evf-cta"><a class="btn btn-beige" href="{url}" target="_blank" rel="noopener">Voir la soirée <i>→</i></a><button class="btn btn-line-beige" type="button" data-ics>+ Ajouter à mon agenda</button></div>
  </div>
</article>''')
        bg, fg = DUOS[i % len(DUOS)]
        cards.append(f'''<li class="evc rv-up" data-date="{iso}" style="--bg:{bg};--fg:{fg}"{' hidden' if i == 0 else ''}>
  <a href="{url}" target="_blank" rel="noopener">
    <div class="evc-img"><img src="{{{{R}}}}media/{v}.jpg?v=5" alt="{'Soirée' if payant else 'Danse'} West Coast Swing chez Origin Swing" loading="lazy"><span class="evc-date"><b>{d.day:02d}</b>{MO[d.month - 1]}<small>{d.year}</small></span></div>
    <div class="evc-body"><p class="evc-day">{JOURS[d.weekday()].capitalize()} · {heure}</p><h3 class="evc-t">{titre}</h3><p class="evc-meta">{'5 € · ' if payant else ''}Saint-Priest</p><span class="evc-go">Détails <i>→</i></span></div>
  </a>
</li>''')
        evs.append({"@type": "DanceEvent", "name": nom, "startDate": iso + ('T' + h.replace('h', ':') if h else ''), "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                    "image": f"https://originswing.fr/media/{v}.jpg?v=5",
                    "location": {"@type": "Place", "name": "Origin Swing", "address": {"@type": "PostalAddress", "streetAddress": "4 rue des Alouettes", "postalCode": "69800", "addressLocality": "Saint-Priest", "addressCountry": "FR"}},
                    **({"offers": {"@type": "Offer", "price": "5", "priceCurrency": "EUR", "url": url}} if payant else {}), "organizer": {"@id": "https://originswing.fr/#ecole"}, "url": url})
    html_ = f'''<section class="sec agenda" id="agenda">
  <div class="wrap">
    <header class="sec-hd sec-hd-row">
      <div>{{{{LAB:Agenda}}}}<h2 class="t-title rv">PROCHAINES SOIREES</h2><p class="t-sub rv">on se voit sur la piste</p></div>
      <a class="link rv" href="https://swinglyon.fr/ecoles/origin-swing/" target="_blank" rel="noopener">Toutes nos dates sur Swing Lyon <i>→</i></a>
    </header>
    <div class="evf-wrap rv-up">
{''.join(feats)}
    </div>
    <h3 class="evc-h">Les dates suivantes</h3>
    <ol class="evc-list">
{''.join(cards)}
    </ol>
    <p class="ev-empty" hidden>Les prochaines dates arrivent bientôt. Retrouve-les sur <a href="https://swinglyon.fr/ecoles/origin-swing/" target="_blank" rel="noopener">Swing Lyon</a>.</p>
  </div>
</section>
'''
    return html_, evs

def page_events():
    p = 'evenements/'
    ag, evs = agenda()
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, bc_ld([('Soirées & stages', p)])] + evs})
    body = head('Soirées et stages de danse swing à Lyon | Origin Swing', "Soirées West Coast Swing et Lindy Hop, stages, workshops et portes ouvertes à Saint-Priest, près de Lyon : l'agenda des événements Origin Swing.", p, '', ldj) + phero(
        'Soirées et stages de danse swing', 'ON DANSE', 'en soirée', [('Soirées & stages', '')], "Après les cours, on danse. Plusieurs fois par an, Origin Swing organise des soirées, des stages et des portes ouvertes, ouverts à tous, élèves ou non.") + f'''
{ag}
{NEWSLETTER_LONGUE}<section class="sec where">
  <div class="wrap">
    <ol class="where-list where-4">
      <li class="rv-up"><span class="step-n">01</span><h2 class="t-h2">Soirées</h2><p>Soirées West Coast Swing et Lindy Hop, souvent précédées d'une initiation pour les débutants.</p></li>
      <li class="rv-up"><span class="step-n">02</span><h2 class="t-h2">Stages &amp; workshops</h2><p>Des ateliers thématiques avec nos profs ou des invités, pour progresser sur un week-end.</p></li>
      <li class="rv-up"><span class="step-n">03</span><h2 class="t-h2">Portes ouvertes</h2><p>Chaque mois de septembre : cours d'essai gratuits dans toutes les danses pour choisir la vôtre.</p></li>
      <li class="rv-up"><span class="step-n">04</span><h2 class="t-h2">Compétitions</h2><p>Nos profs et élèves représentent l'école dans les compétitions de West Coast Swing.</p></li>
    </ol>
    <div class="ev-cta">
      <p>Les prochaines dates sont annoncées sur notre Instagram et dans l'espace d'inscription.</p>
      <a class="btn btn-blue" href="https://app.dansemanager.fr/espace/origin-swing" target="_blank" rel="noopener">Voir les prochaines dates</a>
      <a class="btn btn-line" href="https://www.instagram.com/originswing/" target="_blank" rel="noopener">Suivre sur Instagram</a>
    </div>
  </div>
</section>
''' + cta() + TAIL
    write(p, body)

def page_salle():
    p = 'location-salle/'
    R = '{{R}}'
    D = R + 'contact/?demande=salle#formulaire'
    qa = [
        ("Où se trouvent les salles ?", "Au club EDIFICE Sport, 4 rue des Alouettes à Saint-Priest (69800), à 15 minutes de Lyon. Le bus C25 s'arrête à proximité et un parking privé de 150 places est à disposition."),
        ("Peut-on louer pour un seul créneau ?", "Oui. La location peut être ponctuelle (un atelier, un stage, une répétition), régulière (un créneau chaque semaine) ou à la saison."),
        ("Quels sont les horaires possibles ?", "Les salles sont accessibles 7 jours sur 7 avec des horaires flexibles. Indiquez-nous vos jours et heures souhaités, on vous dit ce qui est libre."),
        ("Quel équipement est fourni ?", "Sonorisation, éclairages et micros-casques dans les salles, vestiaires avec 18 douches, espace détente, climatisation et chauffage. Pour les praticiens : table de soin, chaises et éclairage doux."),
        ("Combien coûte la location ?", "Le tarif dépend de la salle, de la durée et de la fréquence. Envoyez-nous votre demande : on vous répond avec un devis personnalisé."),
    ]
    faq = '\n'.join(f'<details><summary>{q}</summary><div class="faq-a"><p>{a}</p></div></details>' for q, a in qa)
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    place = {"@type": "Place", "name": "Salles EDIFICE Sport Club - Origin Swing", "address": {"@type": "PostalAddress", "streetAddress": "4 rue des Alouettes", "postalCode": "69800", "addressLocality": "Saint-Priest", "addressCountry": "FR"},
             "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in ("Sonorisation", "Éclairage", "Douches", "Vestiaires", "Climatisation", "Parking privé")]}
    ldj = ld({"@context": "https://schema.org", "@graph": [BUSINESS, place, bc_ld([('Location de salle', p)]), faq_ld]})
    hero = phero('Location de salle à Saint-Priest', 'LOUER UNE SALLE', 'deux salles de 150 m²', [('Location de salle', '')],
        'Pour vos cours, ateliers, entraînements ou consultations : des salles équipées son, lumière et micro, ouvertes 7 jours sur 7, avec un grand parking privé.')
    facts = f'''<div class="cfacts wrap">
  <ul class="cfacts-list">
    <li><b>2</b><span>salles disponibles</span></li>
    <li><b>150 m²</b><span>chacune, avec ou sans estrade</span></li>
    <li><b>7j/7</b><span>horaires flexibles</span></li>
    <li><b>150</b><span>places de parking privé</span></li>
  </ul>
</div>
<nav class="subnav" aria-label="Sur cette page"><div class="wrap subnav-in">
  <a href="#salle">La salle</a><a href="#pour-qui">Pour qui ?</a><a href="#equipements">Équipements</a><a href="#formules">Formules</a><a href="#questions">Questions</a>
  <a class="subnav-cta" href="{D}">Demander un devis</a>
</div></nav>'''
    who = [
        ('Associations et clubs', 'Danse, yoga, arts martiaux, fitness…', '#E0EB71', '#083C15', [
            ('Une salle pour vos adhérents', "Des espaces adaptés à toutes sortes d'activités, avec parquet, miroirs et sono."),
            ('Ponctuel ou à la saison', "Un créneau unique, chaque semaine ou toute l'année : une offre flexible, calée sur votre organisation."),
            ('Accès facile', "Parking privé de 150 places et large amplitude horaire : vos adhérents arrivent sans stress."),
        ]),
        ('Professionnels de santé', 'Ostéopathes, masseurs, sophrologues…', '#DBF0DF', '#183229', [
            ('Un espace pour vos consultations', "Des salles aménagées pour les praticiens du bien-être, au calme."),
            ('Équipement adapté', "Table de soin, chaises confortables, éclairage doux : un cadre propice à la détente et à la confidentialité."),
            ('Accessibilité', "Parking privé et créneaux disponibles tous les jours, pour une organisation souple."),
        ]),
    ]
    wcards = ''.join(f'''<article class="rent-who rv-up" style="--bg:{bg};--ink:{ink}">
  <header><h3 class="t-h2">{t}</h3><p>{s}</p></header>
  <ul>{''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in pts)}</ul>
  <a class="btn btn-blue" href="{D}">Demander un devis</a>
</article>''' for t, s, bg, ink, pts in who)
    eq = [('2 salles de 150 m²', 'Avec ou sans estrade, parquet et miroirs'), ('Son et lumière', 'Sonorisation, éclairages, micros-casques'),
          ('18 douches', 'Vestiaires pour vos adhérents'), ('Climatisée et chauffée', 'Confortable en toute saison'),
          ('Espace détente', 'Pour attendre ou se retrouver'), ('Parking privé', '150 places, bus C25 à proximité')]
    eqs = ''.join(f'<li class="rv-up"><span class="eq-n">{i+1:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(eq))
    forms = [('Ponctuelle', 'un atelier, un stage', "Une journée, une soirée ou quelques heures pour un événement, une répétition ou un stage."),
             ('Régulière', 'chaque semaine', "Le même créneau toutes les semaines pour vos cours ou vos consultations."),
             ('À la saison', "toute l'année", "Un créneau réservé de septembre à juin, pour organiser votre saison sereinement.")]
    fcards = ''.join(f'<li class="price rv-up"><h3 class="t-h2">{a}</h3><p class="t-sub">{b}</p><p>{c}</p><p class="rent-quote">Sur devis</p></li>' for a, b, c in forms)
    body = head('Location de salle à Saint-Priest - associations, professionnels | Origin Swing', AUDIT[p]['desc'], p, '', ldj) + hero + facts + f'''
<section class="sec" id="salle">
  <div class="wrap split rent-split">
    <div class="split-txt">
      {lab('La salle')}
      <h2 class="t-title rv">UN LIEU POUR</h2>
      <p class="t-sub rv">vos cours et ateliers</p>
      <p class="sec-lead rv">Vous cherchez un lieu pour vos cours, ateliers ou entraînements ? Nos deux salles de 150 m² chacune sont entièrement équipées et parfaitement adaptées aux associations, cours de danse, sports ou pratiques de bien-être.</p>
      <p class="rv">C'est ici que nous donnons nos cours de danse swing chaque semaine. Vos adhérents profitent aussi des vestiaires avec 18 douches et d'un espace détente, dans un bâtiment climatisé et chauffé.</p>
      <p class="rv"><a class="btn btn-blue" href="{D}">Demander un devis</a> <a class="btn btn-line" href="tel:+33763418803">07 63 41 88 03</a></p>
    </div>
    <div class="rent-media rv-up">
      <figure class="rent-v1"><video src="{R}media/v-c4.mp4" poster="{R}media/v-c4.jpg" muted loop playsinline preload="none" class="inview"></video></figure>
      <figure class="rent-v2"><video src="{R}media/v-c2.mp4" poster="{R}media/v-c2.jpg" muted loop playsinline preload="none" class="inview"></video></figure>
    </div>
  </div>
</section>
<section class="sec rent-who-sec" id="pour-qui">
  <div class="wrap">
    <header class="sec-hd">
      {lab('Pour qui ?')}
      <h2 class="t-title rv">DEUX USAGES</h2>
      <p class="t-sub rv">un même lieu</p>
    </header>
    <div class="rent-who-grid">{wcards}</div>
  </div>
</section>
<section class="sec rent-eq-sec" id="equipements">
  <div class="wrap">
    <header class="sec-hd">
      {lab('Équipements')}
      <h2 class="t-title rv">TOUT EST PRET</h2>
      <p class="t-sub rv">il ne manque que vous</p>
    </header>
    <ul class="rent-eq">{eqs}</ul>
  </div>
</section>
<section class="sec" id="formules">
  <div class="wrap">
    <header class="sec-hd">
      {lab('Formules')}
      <h2 class="t-title rv">A VOTRE RYTHME</h2>
      <p class="t-sub rv">trois façons de louer</p>
      <p class="sec-lead rv">Dites-nous l'activité, le nombre de personnes et les créneaux souhaités : on vous répond rapidement avec les disponibilités et un devis.</p>
    </header>
    <ul class="price-list">{fcards}</ul>
  </div>
</section>
<section class="sec faq-sec" id="questions">
  <div class="wrap faq-grid">
    <header class="sec-hd">
      {lab('Questions')}
      <h2 class="t-title rv">BON A SAVOIR</h2>
      <p class="t-sub rv">avant de réserver</p>
      <p class="rv"><a class="btn btn-blue" href="{D}">Faire ma demande</a></p>
    </header>
    <div class="faq">{faq}</div>
  </div>
</section>
''' + cta('Envie de danser aussi ? Découvrez nos cours de danse swing à Saint-Priest.') + TAIL
    write(p, body)

def page_404():
    body = head('Page introuvable | Origin Swing', "Cette page n'existe pas ou a changé d'adresse.", '404', '/', '') + phero(
        'Page introuvable', 'FAUX PAS', 'ça arrive aux meilleurs', [], "Cette page n'existe pas ou a changé d'adresse. Reprenez le rythme depuis l'accueil.") + '''
<section class="sec"><div class="wrap"><p><a class="btn btn-blue" href="/">Retour à l'accueil</a> <a class="btn btn-line" href="/cours-de-danse/">Les cours de danse</a></p></div></section>
''' + TAIL
    src = body.replace('{{HEADER}}', HEADER).replace('{{FOOTER}}', FOOTER)
    for k, v in {'HDCLS': '', 'LOGO': logo(), 'LOGO_FT': logo('logo-giant'), 'EMB': EMB, 'PL': PL, 'PR': PR}.items(): src = src.replace('{{' + k + '}}', v)
    src = src.replace('{{R}}', '/').replace('{{H}}', '/').replace(' data-soon', '')
    open(ROOT + '404.html', 'w').write(src)

if __name__ == '__main__':
    PAGES += [('', '2026-12-18'), ('cours-de-danse/cours-west-coast-swing-saint-priest/', '2026-12-18')]
    for k in DANCE: dance_page(k)
    page_cours(); page_tarifs(); page_contact(); page_events()
    def cp_filter(bl):
        return [b for b in bl if not (b[0] == 'btn' and b[2].startswith('#'))]
    page_simple('cours-particulier/', 'Cours particulier de West Coast Swing à Lyon | Origin Swing',
        AUDIT['cours-particulier/']['desc'], 'Cours particulier de West Coast Swing', 'EN SOLO', 'avec ton prof',
        'Technique, style, musicalité ou préparation de compétition : un suivi sur mesure avec nos professeurs.', SITE + 'cours-particulier/', cp_filter,
        extra=f'''<div class="cp-book"><p>Pour réserver, contactez directement l'école en précisant le professeur et vos disponibilités.</p><p><a class="btn btn-blue" href="{{{{R}}}}contact/?demande=particulier#formulaire">Demander un cours</a> <a class="btn btn-line" href="tel:+33763418803">07 63 41 88 03</a></p></div>''',
        crname='Cours particulier')
    page_salle()
    # ⚠️ 27/12/2026 : la section 5 (outils utilisés, newsletter, suppression des données) a été corrigée directement dans
    # public/mentions-legales/index.html. La source WordPress d'origine dit encore Hubspot : ne pas régénérer cette page sans reprendre ce texte.
    def ml(bl):
        out = []
        for b in bl:
            if b[0] == 'p' and 'Hébergeur' in b[1]:
                b = ('p', '<strong>Hébergeur</strong> :<br>Cloudflare, Inc.<br>101 Townsend St, San Francisco, CA 94107, États-Unis<br>www.cloudflare.com')
            out.append(b)
        return out
    page_simple('mentions-legales/', 'Mentions légales | Origin Swing', "Mentions légales du site originswing.fr, association Origin Swing à Saint-Priest.",
        'Mentions légales', 'MENTIONS LEGALES', '', '', SITE + 'mentions-legales/', ml)
    for p in ARTS: article(p)
    blog_index()
    for c in CATS: blog_index(c)
    page_404()
    json.dump(PAGES, open(ROOT + 'pages.json', 'w'))
    print(len(PAGES), 'pages')
