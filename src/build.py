import re, html
IMG = '/home/user/os-v5/img/'
def paths(f):
    s = open(IMG + f).read()
    return re.findall(r'<path[^>]*\sd="([^"]+)"', s)
LP = paths('os-logo-principal-sansimage-bleu.svg')
EP = paths('os-embleme-imbrique-bleu.svg')

def logo(cls='logo', pose=True):
    body = ''.join(f'<path d="{d}"/>' for d in LP)
    img = '<image class="logo-pose" href="{{R}}img/pose1.webp" x="174" y="114" width="100" height="108" preserveAspectRatio="xMidYMax meet"/>' if pose else ''
    return f'<svg class="{cls}" viewBox="105 100 740 255" role="img" aria-label="Origin Swing, école de danse"><g fill="currentColor">{body}</g>{img}</svg>'

PL = f'<svg class="pa pa-l" viewBox="69.8 69.8 69.7 140" aria-hidden="true"><path d="{EP[0]}"/></svg>'
PR = f'<svg class="pa pa-r" viewBox="172.6 69.7 69.6 139.9" aria-hidden="true"><path d="{EP[1]}"/></svg>'
EMB = f'<svg class="emb-svg" viewBox="69.8 69.7 172.4 140.1" aria-hidden="true"><path d="{EP[0]}"/><path d="{EP[1]}"/><image class="emb-pose" href="{{{{R}}}}img/pose1.webp" x="128" y="96" width="56" height="88" preserveAspectRatio="xMidYMid meet"/></svg>'
def lab(t): return f'<p class="lab">{PL}<span>{t}</span>{PR}</p>'

DURL = {'wcs': 'cours-de-danse/cours-west-coast-swing-saint-priest/', 'lindy': 'cours-de-danse/cours-de-lindy-hop-saint-priest-lyon/', 'boogie': 'cours-de-danse/cours-de-boogie-a-saint-priest-lyon/', 'solo': 'cours-de-danse/solo-jazz-saint-priest/'}
DANCES = [
 ('wcs', 'WEST COAST SWING', 'la glisse moderne', 'À deux', 'Pop, R&B, funk, blues', "Fluide, élastique et improvisée, elle se danse sur la musique d'aujourd'hui. Notre danse phare : 5 niveaux, mardi et mercredi.", 'West Coast Swing'),
 ('lindy', 'LINDY HOP', 'le swing originel', 'À deux', 'Jazz des années 30-40', "Née à Harlem, rebondissante et joyeuse. L'énergie des big bands et le plaisir de partager la piste.", 'Lindy Hop / Boogie'),
 ('boogie', 'BOOGIE', 'rock, rythme et blues', 'À deux', 'Boogie-woogie, rock', "Des pas vifs, des figures ludiques et des sourires garantis. Enseigné avec le Lindy Hop le mercredi.", 'Lindy Hop / Boogie'),
 ('solo', 'SOLO JAZZ', 'sans partenaire', 'En solo', 'Jazz, swing', "Charleston, jazz steps et musicalité. Idéal pour gagner en style, seul·e ou en complément d'une danse à deux.", 'Solo Jazz'),
]
def dances():
    out = []
    for i, (k, n, sub, a, m, d, f) in enumerate(DANCES):
        out.append(f'''<article class="dance" data-filter="{html.escape(f)}">
  <div class="dance-media"><video src="{{{{R}}}}media/d-{k}.mp4?v=5" poster="{{{{R}}}}media/d-{k}.jpg?v=5" muted loop playsinline preload="none" class="inview"></video></div>
  <div class="dance-txt">
    <p class="dance-n">0{i+1}</p>
    <h3 class="t-title">{n}</h3>
    <p class="t-sub">{sub}</p>
    <ul class="tags"><li>{a}</li><li>{m}</li></ul>
    <p class="dance-d">{d}</p>
    <div class="dance-links"><a class="link" href="{{{{R}}}}{DURL[k]}"{'' if k == 'wcs' else ' data-soon'}>Cours de {n.title().replace('West Coast Swing','West Coast Swing')} <i>→</i></a><a class="link link-soft" href="#planning" data-dance="{html.escape(f)}">Horaires</a></div>
  </div>
</article>''')
    return '\n'.join(out)

LEVELS = [
 ('debutant', 'Débutant', '#E0EB71', '#083C15', "Les fondamentaux et les mouvements essentiels pour danser en soirée.", 'Aucun prérequis'),
 ('intermediaire', 'Intermédiaire', '#DBF0DF', '#183229', "On consolide les bases et on stabilise la technique.", '1 à 2 ans de cours'),
 ('avance', 'Inter / Avancé', '#F6D0AC', '#5E1B2C', "Mouvements complexes, style personnel, répertoire élargi.", '2 à 3 ans de pratique'),
 ('expert', 'Avancé', '#FF8D4E', '#66341D', "Technique avancée, précision et transitions, jusqu'à la compétition.", '4 à 5 ans · validation des profs'),
 ('coaching', 'Perfectionnement', '#F8F3ED', '#524A47', "Pour celles et ceux qui veulent approfondir leur technique : modules thématiques, musicalité, footworks.", 'À partir de 3 ans de WCS · validation des profs'),
]
def levels(extra=None):
    out = []
    for i, (k, n, bg, ink, d, pre) in enumerate(LEVELS):
        x = extra[i] if extra else ''
        out.append(f'''<li class="lvl" style="--bg:{bg};--ink:{ink}">
  <span class="lvl-i">0{i+1}</span>
  <img class="lvl-logo" src="{{{{R}}}}img/os-logo-imbrique-couleur-{k}-1.svg" alt="" loading="lazy">
  <h3 class="t-h2">{n}</h3>
  <p>{d}</p>
  <p class="lvl-pre">{pre}</p>{x}
</li>''')
    return '\n'.join(out)

TEAM = [
 ('alex', 'Alex', 'West Coast Swing'), ('allan', 'Allan', 'West Coast Swing'),
 ('dianeva', 'Dianéva', 'West Coast Swing'), ('teddy', 'Teddy', 'West Coast Swing'),
 ('camille', 'Camille', 'West Coast Swing'), ('vincent', 'Vincent', 'West Coast Swing'),
 ('alexandra', 'Alexandra', 'Lindy Hop, Boogie, Solo Jazz'), ('fred', 'Fred', 'Lindy Hop, Boogie, Solo Jazz'),
]
SZ = {'alex':(259,700),'alexandra':(373,700),'allan':(444,700),'camille':(416,700),'dianeva':(378,700),'fred':(374,700),'teddy':(520,615),'vincent':(470,700)}
def team(only=None):
    T = [t for t in TEAM if not only or t[0] in only]
    return '\n'.join(f'''<li class="prof"><div class="prof-img"><img src="{{{{R}}}}img/team-{k}.webp?v=2" alt="Caricature de {n}" width="{SZ[k][0]}" height="{SZ[k][1]}"></div><p class="prof-n">{n}</p><p class="prof-d">{d}</p></li>''' for k, n, d in T)

def frieze():
    poses = ''.join(f'<img src="{{{{R}}}}img/pose{i}.webp" alt="" loading="lazy">' for i in range(1, 16))
    return f'<div class="fr-track">{PL}{poses}{PR}<span class="fr-word">RIGIN</span></div>'

STORIES = [('c1','Cours','Mardi, West Coast'),('s1','Soirée','Social dance'),('c2','Cours','Les premiers pas'),('s2','Soirée','Sous les lumières'),('c3','Cours','En binôme'),('s3','Soirée','Jusqu\'au bout de la nuit'),('c4','Cours','Débutants'),('s4','Soirée','Tout le monde danse'),('c5','Cours','Mercredi soir'),('s5','Soirée','Lindy & Boogie')]
def stories():
    return '\n'.join(f'''<li class="story"><video src="{{{{R}}}}media/v-{k}.mp4" poster="{{{{R}}}}media/v-{k}.jpg" muted loop playsinline preload="none" class="inview"></video><p><b>{t}</b><span>{d}</span></p></li>''' for k, t, d in STORIES)

import json, os
HEADER = open('/home/user/os-v5/partials_header.html').read()
FOOTER = open('/home/user/os-v5/partials_footer.html').read()
BUSINESS = {"@type": "SportsActivityLocation", "@id": "https://originswing.fr/#ecole", "name": "Origin Swing", "description": "École de danses swing à Saint-Priest, près de Lyon : West Coast Swing, Lindy Hop, Boogie et Solo Jazz.", "url": "https://originswing.fr/", "telephone": "+33763418803", "email": "contact@originswing.fr", "address": {"@type": "PostalAddress", "streetAddress": "4 rue des Alouettes", "postalCode": "69800", "addressLocality": "Saint-Priest", "addressCountry": "FR"}, "areaServed": "Lyon", "priceRange": "290 € - 550 € / saison", "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Tuesday", "Wednesday"], "opens": "19:15", "closes": "22:15"}], "sameAs": ["https://www.instagram.com/originswing/", "https://www.facebook.com/OriginSwing/"]}
WCS_FAQ = [
 ("Où apprendre le West Coast Swing à Lyon ?", "Origin Swing est l'une des écoles de référence pour le West Coast Swing dans la métropole lyonnaise. Cours du débutant au confirmé à Saint-Priest, à 15 minutes du centre de Lyon."),
 ("Combien coûte un cours de West Coast Swing à Lyon ?", "Chez Origin Swing : 290 € par saison pour 1 cours par semaine, 405 € pour 2 cours par semaine, 550 € en pass illimité. Chèques vacances acceptés, paiement en 3 fois sans frais, -10 % pour les inscriptions en couple."),
 ("Faut-il venir en couple pour s'inscrire ?", "Non, la majorité des danseurs s'inscrivent seuls et changent de partenaire pendant les cours. Nous respectons la parité leaders / followers dans chaque groupe : venir en couple te garantit une place réservée, en plus du tarif -10 %."),
 ("Combien de temps avant de savoir danser ?", "Après 2 à 3 mois, tu maîtrises les pas de base (sugar push, side pass, whip). Après 6 mois, tu te sens à l'aise en soirée. Après 1 an, tu danses avec du style et tu improvises."),
 ("Quelle tenue pour un cours de West Coast Swing ?", "Une tenue confortable (jean souple, leggings, t-shirt respirant) et des chaussures à semelle lisse. Évite les baskets de running trop adhérentes et les talons hauts."),
]
def faq_html(items):
    return '\n'.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in items)
def ld(obj): return json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')
LD_HOME = ld({"@context": "https://schema.org", "@graph": [BUSINESS, {"@type": "WebSite", "@id": "https://originswing.fr/#website", "url": "https://originswing.fr/", "name": "Origin Swing", "inLanguage": "fr-FR"}]})
WURL = "https://originswing.fr/cours-de-danse/cours-west-coast-swing-saint-priest/"
LD_WCS = ld({"@context": "https://schema.org", "@graph": [BUSINESS,
  {"@type": "Course", "name": "Cours de West Coast Swing à Saint-Priest", "description": "Cours hebdomadaires de West Coast Swing en 5 niveaux, du débutant au perfectionnement, à Saint-Priest près de Lyon.", "provider": {"@id": "https://originswing.fr/#ecole"}, "inLanguage": "fr", "url": WURL},
  {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://originswing.fr/"}, {"@type": "ListItem", "position": 2, "name": "Cours de danse", "item": "https://originswing.fr/cours-de-danse/"}, {"@type": "ListItem", "position": 3, "name": "West Coast Swing", "item": WURL}]},
  {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in WCS_FAQ]}]})

WCS_SLOTS = [
 '<p class="lvl-when">Mardi 19h15 · Alex &amp; Allan<br>Mercredi 20h15 · Camille &amp; Vincent</p>',
 '<p class="lvl-when">Mardi 20h15 · Dianéva &amp; Teddy<br>Mercredi 21h15 · Camille &amp; Vincent</p>',
 '<p class="lvl-when">Mardi 21h15 · Dianéva &amp; Teddy</p>',
 '<p class="lvl-when">Mardi 20h15 · Alex &amp; Allan</p>',
 '<p class="lvl-when">Mardi 19h15 · Dianéva &amp; Teddy<br>Mardi 21h15 · Alex &amp; Allan</p>',
]
def render(srcfile, outfile, R, H, hdcls=''):
    src = open(srcfile).read()
    parts = {'HEADER': HEADER, 'FOOTER': FOOTER}
    for k, v in parts.items(): src = src.replace('{{' + k + '}}', v)
    rep = {'LOGO': logo(), 'LOGO_BIG': logo('logo-big'), 'LOGO_FT': logo('logo-giant'), 'EMB': EMB, 'PL': PL, 'PR': PR, 'DANCES': dances(), 'LEVELS': levels(), 'LEVELS_WCS': levels(WCS_SLOTS),
           'TEAM': team(), 'TEAM_WCS': team(['alex', 'allan', 'camille', 'vincent', 'dianeva', 'teddy']), 'FRIEZE': frieze(), 'STORIES': stories(),
           'LD_HOME': LD_HOME, 'LD_WCS': LD_WCS, 'FAQ_WCS': faq_html(WCS_FAQ), 'HDCLS': hdcls}
    for k, v in rep.items(): src = src.replace('{{' + k + '}}', v)
    src = re.sub(r'\{\{LAB:([^}]+)\}\}', lambda m: lab(m.group(1)), src)
    src = src.replace('{{R}}', R).replace('{{H}}', H)
    os.makedirs(os.path.dirname(outfile), exist_ok=True)
    open(outfile, 'w').write(src)
    print(outfile, len(src), src.count('{{'))
render('/home/user/os-v5/index.src.html', '/home/user/os-v5/index.html', '', '')
render('/home/user/os-v5/wcs.src.html', '/home/user/os-v5/cours-de-danse/cours-west-coast-swing-saint-priest/index.html', '../../', '../../index.html')
