# pages intérieures : les textes du site officiel, dans une mise en page animée faite pour elles. Fichier lu par construit.py.
# Aucun style ni script de l'ancien site n'est repris : interieur.css et interieur.js font tout, avec maison.css et maison.js.
GRANDES = {p.name.rsplit('-', 1)[0] for p in P_OUVERTURE.glob('*-1600.webp')}
MAISON_SOIR = '1600585154340-be6161a56a0c'
ERREURS = ('404.html', 'en/404.html')
EXCLUES = {'audit.html', 'conciergerie-airbnb.html', 'en/airbnb-booking-management.html', 'en/audit.html', *(('moi.html', *ERREURS) if APERCU else ())}  # anciennes adresses qui renvoient ailleurs ; dans l'aperçu, ni page d'erreur ni réglage des visites
COMMUNE_DE = {'conciergerie-allonnes.html': 'Allonnes', 'conciergerie-arnage.html': 'Arnage', 'conciergerie-change.html': 'Changé', 'conciergerie-coulaines.html': 'Coulaines',
              'conciergerie-la-chapelle-saint-aubin.html': 'La Chapelle-Saint-Aubin', 'conciergerie-mulsanne.html': 'Mulsanne', 'conciergerie-ruaudin.html': 'Ruaudin',
              'conciergerie-saint-saturnin.html': 'Saint-Saturnin', 'conciergerie-sarge-les-le-mans.html': 'Sargé-lès-le-Mans', 'conciergerie-yvre-l-eveque.html': 'Yvré-l’Évêque'}
COUVERTURES = {  # articles sans photo sur le site officiel : un gros plan du film (g:) ou une photo déjà utilisée ailleurs (p:)
    'choisir-conciergerie-airbnb-le-mans': 'g:accueil', 'combien-coute-conciergerie-airbnb-le-mans': 'p:1556911220-bff31c812dba', 'co-hote-ou-conciergerie-difference': 'p:1522708323590-d24dbb6b0267',
    'fixer-frais-de-menage-airbnb': 'g:menage', 'check-list-menage-airbnb': 'p:1581578731548-c64695cc6952', 'boite-a-cles-ou-remise-en-main-propre': 'g:arrivee', 'combien-de-jeux-de-draps-airbnb': 'g:linge',
    'fixer-prix-airbnb-le-mans-saisons-evenements': 'p:1505693416388-ac5ce068fe85', 'gerer-airbnb-a-distance-le-mans': 'g:messages', 'location-moyenne-duree-le-mans': 'p:1502672260266-1c1ef2d93688',
    'rediger-annonce-airbnb-qui-convertit': 'g:photos', 'louer-son-logement-24-heures-du-mans': 'p:' + MAISON_SOIR, 'meuble-de-tourisme-le-mans-regles': 'p:1586023492125-27b2c045efd7',
    'preparer-logement-avis-5-etoiles': 'p:1631049307264-da0ec9d70304', 'renting-your-home-24-hours-of-le-mans': 'p:' + MAISON_SOIR, 'furnished-holiday-let-le-mans-rules': 'p:1586023492125-27b2c045efd7',
    'preparing-your-home-for-5-star-reviews': 'p:1631049307264-da0ec9d70304'}
ETATS = ['0000', '0420', '0900', '1650', '2070']  # la chambre, du départ à l'arrivée (images fixes du film)
FOYER = {'1502672260266': 46, '1505693416388': 34, '1522708323590': 61, '1556911220': 20, '1581578731548': 41, '1584622650111': 91, '1586023492125': 50, '1631049307264': 57, '1600585154340': 62, 'cathedrale': 64}  # partie de la photo à garder quand l'écran est en hauteur (en %)
MI = {
    'fr': dict(etats=[('11 h', 'Les voyageurs partent'), ('11 h 15', 'Le linge est retiré'), ('12 h', 'Le lit est refait'), ('14 h', 'Tout est en place'), ('16 h', 'Les suivants arrivent')], illus='Images d’illustration',
               mini='La même chambre, du départ des voyageurs à l’arrivée des suivants. Images d’illustration.', lire='Lire', voir='Ouvrir', ici='Vous êtes ici', aussi='À lire aussi', compare='Votre commission, à côté de 22 %'),
    'en': dict(etats=[('11 am', 'Guests check out'), ('11.15 am', 'Linen comes off'), ('12 pm', 'The bed is made'), ('2 pm', 'Everything is in place'), ('4 pm', 'The next guests arrive')], illus='Illustration images',
               mini='The same room, from check-out to the next check-in. Illustration images.', lire='Read', voir='Open', ici='You are here', aussi='Further reading', compare='Your commission, next to 22%'),
}


# ---------------------------------------------------------------- petites aides
def F(h): return BeautifulSoup(h, 'html.parser')
def classe(e, *c): e['class'] = [x for x in c if x]
def sans_style(e):
    for x in [e, *e.find_all(True)]:
        if x.get('style') is not None: del x['style']


def photo(ident, r, alt='', sizes='100vw', extra=''):
    extra += f' style="--fx:{FOYER[ident.split("-")[0]]}%"'
    if ident == MAISON_SOIR:
        b = f'{r}images/{ident}-2000'; return f'<img src="{b}.w1200.webp" srcset="{b}.w800.webp 800w, {b}.w1200.webp 1200w, {b}.w1600.webp 1600w, {b}.webp 2000w" sizes="{sizes}" alt="{alt}" width="2000" height="1333" decoding="async"{extra}>'
    b = f'{r}images/ouverture/{ident}'; return f'<img src="{b}-1600.webp" srcset="{b}-900.webp 900w, {b}-1600.webp 1600w" sizes="{sizes}" alt="{alt}" width="1600" height="1067" decoding="async"{extra}>'


def grande(src):
    """Identifiant de la photo si on l'a en grand."""
    m = re.search(r'images/(\d{10,}-[0-9a-f]+)-\d+(?:\.w\d+)?\.webp', src); return m.group(1) if m and (m.group(1) in GRANDES or m.group(1) == MAISON_SOIR) else None


def visuel(slug, r, sizes, extra=' loading="lazy"', alt=''):
    """Image d'un article : (balise, vrai si elle est en hauteur)."""
    k, nom = COUVERTURES[slug].split(':'); return (gros_plan(nom, r, alt, sizes, extra), True) if k == 'g' else (photo(nom, r, alt, sizes, extra), False)


def credit(src, lang):
    """Auteur et licence d'une photo de Wikimedia Commons, repris de la page « Que faire au Mans »."""
    if 'activites/' not in src: return ''
    nom = re.sub(r'-hd$', '', Path(src).stem)
    for im in soupe(lis('que-faire-au-mans.html')).select('figure img'):
        if Path(im['src']).stem == nom:
            t = dedans(im.find_parent('figure').find('figcaption')).strip()
            return '<p class="mz-ouvre__credit">' + (t if lang == 'fr' else re.sub(r'^Photo\s*:\s*', 'Photo: ', t)) + '</p>'
    raise SystemExit('crédit introuvable : ' + src)


# ---------------------------------------------------------------- morceaux d'une section
def boutons(e):
    for b in e.select('.btn'):
        plein = 'btn--primary' in b['class']
        for x in b.select('svg'): x.decompose()
        classe(b, 'mz-btn', plein and 'mz-btn--plein')
        if b.name == 'a' and plein: b.append(F(FLECHE))
    for b in e.select('.btn-row'): classe(b, 'mz-btns', 'btn-row')


def liens(e):
    """Un lien seul dans son paragraphe devient un lien avec une flèche ; les autres restent dans le texte."""
    for a in e.select('a.link'):
        p = a.parent
        if p.name in ('p', 'div') and p.get_text(strip=True) == a.get_text(strip=True): classe(a, 'mz-lien'); a.append(F(FLECHE))
        else: del a['class']


def rangs(e):
    for ul in e.select('ul.rows'):
        dates = bool(ul.select('li .rows__value') and ul.select('li p')); classe(ul, 'mz-rangs', 'rows--spec' in ul['class'] and 'mz-rangs--spec', dates and 'mz-dates')
        for i, li in enumerate(ul.find_all('li', recursive=False)):
            sans_style(li); classe(li, 'mz-rv'); li['style'] = f'--d:{min(i, 5) * .07:.2f}s'
            n, v = li.select_one('.rows__name'), li.select_one('.rows__value')
            if n: classe(n, 'mz-rang__n')
            if v: classe(v, 'mz-rang__v')
            for p in li.select('p'):
                if not p.get_text(strip=True): p.decompose()


def coches(e):
    for ul in e.select('ul.checks'):
        classe(ul, 'mz-coches')
        for i, li in enumerate(ul.find_all('li', recursive=False)): classe(li, 'mz-rv'); li['style'] = f'--d:{i * .09:.2f}s'; li.insert(0, F(COCHE))


def places(e): return [x for x in e.get('class', []) if re.match(r'(span|start)-\d+$', x)]


def cadres(e, r):
    for f in e.select('.frame'):
        im = f.select_one('img'); g = grande(im['src']); alt = html.escape(im.get('alt', '')); s = '(max-width:980px) 130vw, 62vw'
        if not g: raise SystemExit('photo de section sans grande version : ' + im['src'])
        f.replace_with(F(f'<figure class="mz-cadre {" ".join(places(f))}">{photo(g, r, alt, s, " loading=" + chr(34) + "lazy" + chr(34))}</figure>'))


def questions(e):
    for q in e.select('.faq'):
        q.replace_with(F('<div class="mz-questions">' + ''.join(f'<details class="mz-rv"><summary>{dedans(x.h3)}</summary><p>{dedans(x.p)}</p></details>' for x in q.select('.faq__item')) + '</div>'))


def cartons(e):
    for a in e.select('.card--plan'):
        classe(a, 'mz-plan', 'mz-rv', *places(a)); a['data-incline'] = '5'
        for x in a.select('.price'): classe(x, 'mz-plan__prix')
        for x in a.select('.t-stat'): del x['class']; x['data-compte'] = ''
        for x in a.select('.plan-opts'): classe(x, 'mz-plan__plus')
        for x in a.select('.plan-opts__t'): del x['class']
    for p in e.select('p.launch'): classe(p, 'mz-lance', 'mz-rv')


def apparitions(e):
    """Les blocs d'une colonne arrivent l'un après l'autre."""
    for col in e.select('.mz-col'):
        k = 0
        for x in col.find_all(True, recursive=False):
            if x.name in ('h2', 'ul', 'form', 'details') or 'mz-rv' in x.get('class', []) or 'mz-questions' in x.get('class', []): continue
            x['class'] = x.get('class', []) + ['mz-rv']; x['style'] = f'--d:{k * .08:.2f}s'; k += 1


def generique(sec, c):
    """Une section ordinaire : on garde sa structure, avec nos classes."""
    e = F(str(sec)); s = e.find('section'); r = c['r']; sans_style(s)
    boutons(s); liens(s); rangs(s); coches(s); cadres(s, r); questions(s); cartons(s)
    for w in s.select('.wrap'): classe(w, 'mz-in')
    for h in s.select('h2'):
        if 'h3' in h.get('class', []): classe(h, 'mz-h3')
        else: h['data-mots'] = ''
    for x in s.select('.t-lead'): classe(x, 'mz-chapo')
    for x in s.select('.t-small'): classe(x, 'mz-petit')
    for x in s.select('.muted'): classe(x, 'mz-doux')
    for g in s.select('.grid'):
        enfants = g.find_all(True, recursive=False)
        if len(enfants) == 1 and 'prose' in enfants[0].get('class', []) and enfants[0].find('h2', recursive=False):  # un titre et du texte : le titre reste à gauche pendant la lecture
            t = enfants[0]; h = t.find('h2', recursive=False).extract(); classe(t, 'mz-prose', 'mz-col'); classe(g, 'mz-duo'); g.insert(0, h)
        else:
            classe(g, 'mz-grille')
            for x in enfants:
                if x.name in ('div', 'article') and 'mz-plan' not in x.get('class', []): classe(x, 'mz-col', *places(x), 'prose' in x.get('class', []) and 'mz-prose')
    for x in s.select('.section-head--split'): classe(x, 'mz-tete2', 'mz-col' if x.find('p', recursive=False) else None)
    for x in s.select('.zone-inline'): classe(x, 'mz-pastilles', 'mz-rv')
    for x in s.select('[class*=stack-]'): x['class'] = [y for y in x['class'] if not y.startswith('stack-')]
    apparitions(s); classe(s, 'mz-sec'); return str(s)


# ---------------------------------------------------------------- sections faites sur mesure
def sec_services(sec, c):
    """Les sept services : une image reste à l'écran et change avec le texte."""
    lis_ = ''
    for i, li in enumerate(sec.select('ul.rows > li')):
        lis_ += f'<li><figure>{gros_plan(MENAGES[i], c["r"], "", "(max-width:980px) 92vw, 42vw")}</figure><h3>{dedans(li.select_one(".rows__name"))}</h3><p>{dedans(li.p)}</p></li>'
    return f'<section class="mz-sec mz-je" id="je" aria-labelledby="je-h"><div class="mz-in"><h2 id="je-h" data-mots>{dedans(sec.h2)}</h2><div class="mz-je__g"><div class="mz-je__c"><div class="mz-je__v"></div></div><ol class="mz-je__l">{lis_}</ol></div></div></section>'


def sec_travail(sec, c):
    """Pourquoi Le Mans Conciergerie : la phrase s'éclaire mot à mot."""
    li = ''.join(f'<li class="mz-rv" style="--d:{i * .1:.1f}s"><h3>{dedans(x.select_one(".rows__name"))}</h3><p>{dedans(x.p)}</p></li>' for i, x in enumerate(sec.select('ul.rows > li')))
    return f'<section class="mz-sec mz-moi" id="travail" aria-labelledby="tr-h"><div class="mz-in"><h2 id="tr-h" class="mz-sur">{dedans(sec.h2)}</h2><p class="mz-manif">{dedans(sec.select_one(".t-lead"))}</p><ul class="mz-trois">{li}</ul></div></section>'


def carte_zone(c, ici=None):
    noms = list(COMMUNES); t = carte(c['lang'], noms, c['r'], None, lambda n: n)
    if ici:
        k = noms.index(ici); t = re.sub(rf'(<path [^>]*data-c="{k}")', r'\1 class="est-ici"', t); t, n = re.subn(rf'class="(mz-carte__p[^"]*)" style="--i:{k}"', rf'class="\1 est-ici" style="--i:{k}"', t); assert n == 1, ici
    return t


def sec_zone(sec, c):
    """Les communes : la carte montre où l'on est, la liste mène aux autres."""
    noms = list(COMMUNES); ici = COMMUNE_DE[c['f']]; li = ''
    for x in sec.select('ul.rows > li'):
        a = x.a; n = COMMUNE_DE.get(Path(a['href']).name); p = x.p.get_text(strip=True) if x.p else ''
        li += f'<li><a href="{a["href"]}"{f" data-c={chr(34)}{noms.index(n)}{chr(34)}" if n else ""}><span>{dedans(a)}{f"<small>{dedans(x.p)}</small>" if p else ""}</span>{FLECHE}</a></li>'
    p = ''.join(f'<p class="mz-chapo mz-rv">{dedans(x)}</p>' for x in sec.select('.prose > p'))
    return f'<section class="mz-sec mz-zone" id="zone" aria-labelledby="zone-h"><div class="mz-in mz-lieux"><div><h2 id="zone-h" data-mots>{dedans(sec.h2)}</h2>{p}<ul>{li}</ul></div><div class="mz-lieux__c">{carte_zone(c, ici)}</div></div></section>'


def sec_audit(sec, c):
    e = F(str(sec.select_one('.section-head--split'))); boutons(e); b = e.select_one('.mz-btns')
    return f'<section class="mz-appel" id="audit" aria-labelledby="audit-h"><div class="mz-in"><h2 id="audit-h" data-mots>{dedans(sec.h2)}</h2><div class="mz-appel__d"><p class="mz-rv">{dedans(sec.select_one(".t-lead"))}</p><div class="mz-btns btn-row mz-rv" style="--d:.1s">{dedans(b)}</div></div></div></section>'


def sec_maison(sec, c):
    """Les vraies photos de la maison de Mulsanne : trois colonnes qui n'avancent pas à la même vitesse."""
    fig = ''
    for i, f in enumerate(sec.select('figure.tile')):
        im = img_maison(re.search(r'maison-mulsanne-([a-z-]+)-1200', f.img['src']).group(1), c['r'], '(max-width:700px) 72vw, 600px', f.img['alt']); fig += f'<figure class="mz-tuile" data-col="{i % 3}"><div>{im}</div><figcaption>{dedans(f.figcaption)}</figcaption></figure>'
    q = sec.select_one('figure.quote'); pr = ''.join(f'<p class="{"mz-petit" if "t-small" in p.get("class", []) else ""} mz-rv">{dedans(p)}</p>'.replace('class=" mz-rv"', 'class="mz-rv"') for p in sec.select('.prose > p')); accord = 'Photos publiées avec l’accord de l’hôte.'; assert accord in pr; pr = pr.replace(accord, H['fr']['vrai_n'])
    return f'''<section class="mz-sec mz-chez" id="maison" aria-labelledby="maison-h"><div class="mz-in"><div class="mz-tete2"><h2 id="maison-h" data-mots>{dedans(sec.h2)}</h2><p class="mz-chapo mz-rv">{dedans(sec.select_one('.t-lead'))}</p></div>
    <div class="mz-tuiles">{fig}</div>
    <div class="mz-grille"><div class="mz-prose mz-col span-6">{pr}</div><figure class="mz-cite span-5 start-8 mz-rv"><blockquote>{dedans(q.blockquote)}</blockquote><figcaption>{dedans(q.figcaption)}</figcaption></figure></div></div></section>'''


def sec_calcul(sec, c):
    """Le calculateur garde ses champs ; les montants glissent et deux barres comparent les commissions."""
    e = F(generique(sec, c)); f = e.select_one('form'); classe(f, 'mz-compte', *places(sec.select_one('form')))
    for x in f.select('.calc__in'): classe(x, 'mz-compte__e')
    for x in f.select('.calc__out'): classe(x, 'mz-compte__s')
    for x in f.select('.calc__main'): classe(x, 'mz-compte__g')
    for x in f.select('.t-stat, .calc__cmp'): del x['class']
    f.select_one('.mz-compte__s').insert_after(F(f'<div class="mz-duel" aria-hidden="true"><p>{MI[c["lang"]]["compare"]}</p><i style="--v:.682"><b>15&nbsp;%</b></i><i><b>22&nbsp;%</b></i></div>' if c['lang'] == 'fr' else f'<div class="mz-duel" aria-hidden="true"><p>{MI["en"]["compare"]}</p><i style="--v:.682"><b>15%</b></i><i><b>22%</b></i></div>'))
    return str(e)


def sec_formules(sec, c):
    """Les prix du ménage : une ligne dorée, plus longue quand le logement est plus grand."""
    e = F(generique(sec, c)); ul = e.select_one('.mz-rangs--spec'); ul['class'].append('mz-tailles'); prix = [int(re.sub(r'\D', '', x.get_text()) or 0) for x in ul.select('.mz-rang__v')]
    for li, v in zip(ul.select('li'), prix): li['style'] += f';--v:{v / max(prix) if v else 1:.3f}'; v or li['class'].append('est-devis')
    return str(e)


def sec_contact1(sec, c):
    """Page Contact : les coordonnées, et la carte animée à la place de la carte extérieure."""
    e = F(str(sec)); g = e.select_one('.span-6'); boutons(g); lis_ = ''.join(f'<div><dt>{dedans(x.select_one(".rows__name"))}</dt><dd>{re.sub(chr(32) + "class=" + chr(34) + "link" + chr(34), "", dedans(x.select_one(".rows__value")))}</dd></div>' for x in g.select('li'))
    note = e.select_one('iframe').find_next('p'); mention = re.search(r'\s*(Carte|Map) ©[^.]*\.', note.get_text())  # notre carte ne vient pas d'OpenStreetMap
    return f'''<section class="mz-sec mz-bonjour" aria-labelledby="hero-h"><div class="mz-in mz-lieux"><div><h1 id="hero-h" data-mots>{dedans(g.h1)}</h1><p class="mz-chapo mz-rv">{dedans(g.select_one('.t-lead'))}</p><div class="mz-btns btn-row mz-rv">{dedans(g.select_one('.mz-btns'))}</div><dl class="mz-coord mz-rv">{lis_}</dl></div>
    <div class="mz-lieux__c">{carte_zone(c)}<p class="mz-petit">{html.escape(note.get_text().replace(mention.group(0), '') if mention else note.get_text(), quote=False).strip()}</p></div></div></section>'''


def sec_contact2(sec, c):
    t = H[c['lang']]; coord = ''.join(f'<div><dt>{dedans(x.select_one(".rows__name"))}</dt><dd>' + dedans(x.select_one('.rows__value')).replace(' class="link"', '').replace('class="link" ', '') + '</dd></div>' for x in sec.select('.rows--spec li'))
    brut = lis(c['f']); i = brut.index('<form class="form'); form = brut[i:brut.index('</form>', i) + 7]
    form = re.sub(r'<form class="form[^"]*"', f'<form class="form mz-rv" data-pas1="{t["pas1"]}" data-pas2="{t["pas2"]}" data-continuer="{t["continuer"]}" data-retour="{t["retour"]}"', form).replace('class="btn btn--primary"', 'class="mz-btn mz-btn--plein"').replace('class="link" ', '').replace(' class="link"', '')
    return f'''<section class="mz-contact" id="contact" aria-labelledby="contact-h">
    <div class="mz-contact__ph" aria-hidden="true">{film_img('2070', c['r'], extra=' loading="lazy"')}</div>
    <div class="mz-in mz-contact__in"><div><h2 id="contact-h" data-mots>{dedans(sec.h2)}</h2><p class="mz-contact__txt mz-rv">{dedans(sec.select_one('.t-lead'))}</p><dl class="mz-coord mz-rv">{coord}</dl></div>
    {form}</div>
  </section>'''


def mini_film(c):
    """La chambre passe de défaite à prête pendant qu'on descend : cinq images fixes, un trait doré qui balaie l'écran."""
    m = MI[c['lang']]; im = ''.join(f'<div class="mz-mini__i" style="--i:{i}">{film_img(n, c["r"], extra=" loading=" + chr(34) + "lazy" + chr(34))}</div>' for i, n in enumerate(ETATS))
    et = ''.join(f'<li><b>{h}</b><span>{x}</span></li>' for h, x in m['etats'])
    return f'<div class="mz-mini" role="img" aria-label="{m["mini"]}"><div class="mz-mini__s"><div class="mz-mini__f">{im}<i class="mz-mini__t"></i></div><ol aria-hidden="true">{et}</ol><p aria-hidden="true">{m["illus"]}</p></div></div>'


SUR_MESURE = {'je': sec_services, 'travail': sec_travail, 'zone': sec_zone, 'audit': sec_audit, 'maison': sec_maison, 'calcul': sec_calcul, 'formules': sec_formules}
SOMBRES = {'zone'}  # la carte est dessinée pour un fond de nuit


# ---------------------------------------------------------------- ouverture d'une page
def ouverture(sur, titre, suite, media, r, faits='', cred='', genre='', ident='hero-h'):
    s = f'<p class="mz-sur mz-ouvre__s">{sur}</p>' if sur else ''
    return f'''<section class="mz-ouvre{genre}" aria-labelledby="{ident}">
    <div class="mz-ouvre__ph"><div class="mz-ouvre__f">{media}</div></div>
    <div class="mz-ouvre__in"><div class="mz-ouvre__t">{s}<h1 id="{ident}" data-mots>{titre}</h1></div><div class="mz-ouvre__c">{suite}</div>{faits}</div>
    {cred}
  </section>'''


def media_ouverture(img, r):
    """(balise, genre) : pleine page si la photo est assez grande, sinon dans un cadre."""
    alt = html.escape(img.get('alt', '')); g = grande(img['src']); x = ' fetchpriority="high"'
    if g: return photo(g, r, alt, '(max-width:860px) 170vw, 112vw', x), ''
    if 'cathedrale-hd' in img['src']:
        b = img['src'][:-5]; return f'<img src="{b}.webp" srcset="{b}.w800.webp 800w, {b}.w1200.webp 1200w, {b}.webp 1800w" sizes="(max-width:860px) 170vw, 112vw" alt="{alt}" width="1800" height="1193" decoding="async"{x} style="--fx:{FOYER["cathedrale"]}%">', ''
    ss = f' srcset="{img["srcset"]}" sizes="(max-width:860px) 100vw, 640px"' if img.get('srcset') else ''
    return f'<img src="{img["src"]}"{ss} alt="{alt}" width="{img["width"]}" height="{img["height"]}" decoding="async"{x}>', ' mz-ouvre--cadre'


def ouverture_kit(sec, c):
    cp = sec.select_one('.hero-copy'); boutons(cp); im = sec.select_one('.hero-visual img'); media, genre = media_ouverture(im, c['r']); d = cp.select_one('dl.hero-facts'); faits = ''
    if d: faits = '<dl class="mz-faits">' + ''.join(f'<div><dt>{dedans(x.dt)}</dt><dd data-compte>{dedans(x.dd)}</dd></div>' for x in d.select('div')) + '</dl>'
    suite = f'<p class="mz-chapo">{dedans(cp.select_one(".t-lead"))}</p>' + (str(cp.select_one('.mz-btns')) if cp.select_one('.mz-btns') else '')
    return ouverture(dedans(cp.select_one('.hero-notice')), dedans(cp.h1), suite, media, c['r'], faits, credit(im['src'], c['lang']), genre)


def simple(titre, suite='', plus=''):
    """Ouverture sans photo : textes légaux et liste des articles."""
    return f'<section class="mz-sec mz-simple" aria-labelledby="hero-h"><div class="mz-in"><h1 id="hero-h" data-mots>{titre}</h1>{suite}{plus}</div></section>'


# ---------------------------------------------------------------- articles et liste
def fiche_article(href, slug, theme, titre, texte, c, niveau='h2', une=False, detail=''):
    im, haut = visuel(slug, c['r'], '(max-width:700px) 92vw, 58vw' if une else '(max-width:700px) 40vw, 400px')
    return f'<li class="mz-art{" mz-art--une" if une else ""} mz-rv" data-curseur="{MI[c["lang"]]["lire"]}"><div class="mz-art__ph{" est-haut" if haut else ""}">{im}</div><div class="mz-art__t"><p class="mz-sur">{theme}{f"<span>{detail}</span>" if detail else ""}</p><{niveau}><a href="{href}">{titre}</a></{niveau}><p>{texte}</p></div></li>'


def textes_articles():
    """Titre, thème et résumé de chaque article, repris de la page Blog : ils servent aussi sous « À lire aussi »."""
    d = {}
    for x in soupe(lis('blog.html')).select('li.post-item'): d[Path(x.a['href']).stem] = (dedans(x.select_one('.lap__n')), dedans(x.a), dedans(x.find_all('p')[-1]))
    return d
ARTICLES = textes_articles()


def lecture(texte, sommaire, cote, titre_sommaire):
    s = f'<nav class="mz-sommaire" aria-label="{titre_sommaire}"><p>{titre_sommaire}</p>{sommaire}</nav>' if sommaire else ''
    return f'<div class="mz-feuille mz-sec--creme"><div class="mz-sec mz-lecture"><div class="mz-in mz-lecture__g">{s}<div class="mz-prose mz-texte">{texte}</div>{cote}</div></div></div>'


def texte_article(e):
    """Le texte d'un article : boutons et encadrés à nous, listes et liens d'origine."""
    boutons(e)
    for a in e.select('a.link'): del a['class']
    for x in e.select('.article-cta'): classe(x, 'mz-encart', 'mz-rv')
    for x in e.select('.box'): classe(x, 'mz-astuce', 'mz-rv')
    for x in e.select('blockquote'): classe(x, 'mz-rv')
    for h in e.select('h2'): classe(h, 'mz-rv')
    return dedans(e)


def article(main, c, ancien):
    slug = Path(c['f']).stem; a = main.article; r = c['r']; lang = c['lang']; blog = 'Blog'; apres = ''
    if ancien:
        fil = a.select_one('.crumb'); lead = a.select_one('.prose > .lead'); toc = a.select_one('nav.toc'); corps = a.select_one('.prose'); titre = dedans(a.h1); meta = a.select_one('.article-head .meta')
        sur = f'<a href="{fil.select("a")[-1]["href"]}">{dedans(fil.select("a")[-1])}</a> · {dedans(a.select_one(".tag"))}'; infos = ' · '.join(dedans(x) if x.name != 'time' else str(x) for x in meta.find_all(['span', 'time'], recursive=False) if not x.get('aria-hidden'))
        nom_toc = dedans(toc.b); liste = str(toc.ol); chapo = dedans(lead); lead.decompose(); toc.decompose(); cote = ''
        for b in main.select('section.sand'):
            l = ''.join(fiche_article(p['href'], Path(p['href']).stem, dedans(p.select_one('.tag')), dedans(p.h3), dedans(p.select_one('.bd > p')), c, 'h3', detail=dedans(p.select('.meta span')[1])) for p in b.select('a.post')); lien_ = b.select_one('.head a')
            apres += f'<section class="mz-sec mz-suite"><div class="mz-in"><div class="mz-tete2"><h2 data-mots>{dedans(b.h2)}</h2><p><a class="mz-lien" href="{lien_["href"]}">{dedans(lien_)}{FLECHE}</a></p></div><ul class="mz-arts">{l}</ul></div></section>'
    else:
        corps = a.select_one('.prose'); f = corps.select_one('p.t-small.muted'); d = dedans(f).split(' · '); f.decompose(); sur = f'{d[0].replace(" class=" + chr(34) + "link" + chr(34), "").replace("class=" + chr(34) + "link" + chr(34) + " ", "")} · {d[1]}'; infos = ' · '.join(d[2:])
        titre = dedans(a.h1); a.h1.decompose(); lead = corps.select_one('.t-lead'); chapo = dedans(lead); lead.decompose(); toc = corps.select_one('nav.toc'); nom_toc = toc.b.get_text(); liste = str(toc.ol); toc.decompose()
        cote = a.select_one('aside.article-side'); groupes = cote.select('ul.side-links'); noms = [dedans(x) for x in cote.select('p > b')]
        l = ''
        for x in groupes[0].select('a'): s = Path(x['href']).stem; l += fiche_article(x['href'], s, ARTICLES[s][0], dedans(x), ARTICLES[s][2], c, 'h3')
        apres = f'<section class="mz-sec mz-suite"><div class="mz-in"><div class="mz-tete2"><h2 data-mots>{noms[0]}</h2><p><a class="mz-lien" href="{r}blog.html">{blog}{FLECHE}</a></p></div><ul class="mz-arts">{l}</ul></div></section>'
        cote = ''.join(f'<aside class="mz-lecture__d"><p>{n}</p><ul>' + ''.join(f'<li><a href="{x["href"]}">{dedans(x)}{FLECHE}</a></li>' for x in g.select('a')) + '</ul></aside>' for n, g in zip(noms[1:], groupes[1:]))
    im, haut = visuel(slug, r, '(max-width:860px) 110vw, 40vw' if COUVERTURES[slug].startswith('g:') else '(max-width:860px) 170vw, 112vw', ' fetchpriority="high"')
    haut_ = ouverture(sur, titre, f'<p class="mz-chapo">{chapo}</p><p class="mz-petit mz-ouvre__m">{infos}</p>', im, r, genre=' mz-ouvre--article' + (' mz-ouvre--cadre mz-ouvre--haut' if haut else ''))
    return '<div class="mz-prog" aria-hidden="true"></div>', f'<article>{haut_}{lecture(texte_article(corps), liste, cote, nom_toc)}</article>{apres}'


def liste_articles(main, c):
    s = main.section; l = ''
    for i, x in enumerate(s.select('li.post-item')):
        k = Path(x.a['href']).stem; l += fiche_article(x.a['href'], k, *ARTICLES[k], c, une=i == 0)
    return simple(dedans(s.h1), f'<p class="mz-chapo mz-rv">{dedans(s.select_one(".t-lead"))}</p>', f'<ul class="mz-arts">{l}</ul>').replace('mz-simple"', 'mz-simple mz-blog"')


def liste_anglaise(main, c):
    h = main.select_one('.phero'); boutons(h); filtres = main.select_one('#blog-filters'); l = ''
    for x in h.select('h1 em'): x.unwrap()
    for i, p in enumerate(main.select('.posts a.post')):
        l += fiche_article(p['href'], Path(p['href']).stem, dedans(p.select_one('.tag')), dedans(p.h3), dedans(p.select_one('.bd > p')), c, une=i == 0, detail=dedans(p.select('.meta span')[1])).replace('<li class="', f'<li data-theme="{p["data-cat"]}" class="', 1)
    media, genre = media_ouverture(h.select_one('figure img'), c['r']); b = h.select_one('a.mz-btn'); classe(b, 'mz-btn'); b.append(F(FLECHE))
    f = ''.join(f'<button type="button" data-v="{b_["data-v"]}" aria-pressed="{b_["aria-pressed"]}">{dedans(b_)}</button>' for b_ in filtres.select('button'))
    return ouverture('', dedans(h.h1), f'<p class="mz-chapo">{dedans(h.select_one(".lead"))}</p><div class="mz-btns btn-row">{b}</div>', media, c['r'], genre=genre) + f'<section class="mz-sec mz-blog" aria-label="{filtres["aria-label"]}"><div class="mz-in"><div class="mz-puces" role="group" aria-label="{filtres["aria-label"]}">{f}</div><ul class="mz-arts">{l}</ul></div></section>'


# ---------------------------------------------------------------- que faire au Mans
def activites(main, c):
    h = main.select_one('.phero'); im = h.select_one('figure img'); media, genre = media_ouverture(im, c['r']); lang = c['lang']
    for x in h.select('h1 em'): x.unwrap()
    ch = h.select_one('nav.chips'); puces = f'<nav class="mz-puces" aria-label="{ch["aria-label"]}">' + ''.join(f'<a href="{a["href"]}">{dedans(a)}</a>' for a in ch.select('a')) + '</nav>'
    t = ouverture('', dedans(h.h1), f'<p class="mz-chapo">{dedans(h.select_one(".lead"))}</p>{puces}', media, c['r'], cred=credit(im['src'], lang), genre=genre + ' mz-ouvre--ville')
    hint = main.select_one('p.hint')
    for i, th in enumerate(main.select('.theme')):
        cartes = ''
        for a in th.select('article'):
            f = a.select_one('figure'); b = a.select_one('.act-open'); classe(b, 'act-open'); img = ''
            if f:
                p = f.img; p['sizes'] = '(max-width:700px) 82vw, 400px'; p['loading'] = 'lazy'; img = f'<figure class="mz-act__ph"><div>{p}</div><figcaption>{dedans(f.figcaption)}</figcaption></figure>'
            else: img = f'<div class="mz-act__ph mz-act__ph--vide" aria-hidden="true">{a.select_one(".act-ill svg")}</div>'
            cartes += f'<article class="card-s act mz-act mz-rv" data-curseur="{MI[lang]["voir"]}">{img}<h3>{b}</h3><p>{dedans(a.select_one(".act-bd > p"))}</p><span class="mz-act__l" aria-hidden="true">{re.sub(r"<svg.*?</svg>", "", dedans(a.select_one(".act-more")), flags=re.S).strip()}{FLECHE}</span></article>'
        th.h2.svg.decompose(); h2 = f'<h2 id="{th["id"]}-h" data-mots>{dedans(th.h2)}</h2>'
        if i == 0 and hint: h2 = f'<div class="mz-tete2">{h2}<p class="mz-doux mz-rv">{dedans(hint)}</p></div>'  # le mode d'emploi arrive avant les premières cartes
        s = f'<section class="mz-sec mz-theme" id="{th["id"]}" aria-labelledby="{th["id"]}-h"><div class="mz-in">{h2}<div class="mz-acts">{cartes}</div></div></section>'
        t += f'<div class="mz-feuille mz-sec--creme">{s}</div>' if i % 2 else s
    s = main.select('section')[1]; o = s.select_one('.ot-box'); cr = s.select_one('details.credits'); w = main.select_one('.owner-box'); boutons(w)
    t += f'<section class="mz-sec mz-infos"><div class="mz-in"><div class="mz-infos__o mz-rv">{dedans(o.p)}</div><p class="mz-petit mz-rv">{dedans(s.select_one(".maj-note"))}</p><details class="mz-credits" id="credits"><summary>{dedans(cr.summary)}</summary>{"".join(str(x) for x in cr.find_all(["p", "ul"], recursive=False))}</details></div></section>'
    t += f'<section class="mz-appel"><div class="mz-in"><h2 data-mots>{dedans(w.h2)}</h2><div class="mz-appel__d"><p class="mz-rv">{dedans(w.p)}</p><div class="mz-btns btn-row mz-rv">{str(w.select_one("a.mz-btn")).replace(chr(34) + "mz-btn" + chr(34), chr(34) + "mz-btn mz-btn--plein" + chr(34)).replace("</a>", FLECHE + "</a>")}</div></div></div></section>'
    for d in main.select('dialog.fiche'): sans_style(d); t += str(d)
    return t


# ---------------------------------------------------------------- assemblage
def tete_interieure(t, r):
    """L'en-tête officiel, sans les anciens styles ni scripts."""
    t = t[t.index('<head>'):t.index('</head>') + 7]
    for motif in (r'<link rel="preload" as="image"[^>]*>\n?', r'<link rel="stylesheet"[^>]*>\n?', r'<style>.*?</style>\n?', r"<script>document\.documentElement\.classList\.add\('m-enter'\).*?</script>\n?", r"<script>document\.documentElement\.classList\.add\('js'\).*?</script>\n?",
                  r'<script[^>]*src="[^"]*que-faire\.js"[^>]*></script>\n?'): t = re.sub(motif, '', t, flags=re.S)
    t = re.sub(r'<meta name="theme-color"[^>]*>', '<meta name="theme-color" content="#0b111d">\n<meta name="color-scheme" content="dark">', t)
    return t.replace('</head>', f'<link rel="stylesheet" href="{r}assets/maison.css?v={VERSION}">\n<link rel="stylesheet" href="{r}assets/interieur.css?v={VERSION}">\n{MARQUE_JS}\n</head>', 1)


def typo_page(t, lang):
    """Mêmes espaces insécables que sur l'accueil, dans le contenu de la page seulement (jamais dans un script)."""
    m = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', t, flags=re.S); return ''.join(x if x.startswith(('<script', '<style')) else typo(x, lang) for x in m)


def titre_pret(t):
    """Le titre principal est coupé en mots dans la page elle-même : il s'affiche sans attendre le script."""
    def coupe(m):
        i, d = 0, []
        for x in re.split(r'(<[^>]+>|[ \t\n\r]+)', m[2]):
            if not x: continue
            if x.startswith('<'): d.append(x)
            elif not x.strip(' \t\n\r'): d.append(' ')
            else: d.append(f'<span class="mz-m"><span style="--i:{i}">{x}</span></span>'); i += 1
        return f'<h1 id="{m[1]}" class="mz-h1">{"".join(d)}</h1>'
    return re.sub(r'<h1 id="([^"]+)" data-mots>(.*?)</h1>', coupe, t, count=1, flags=re.S)


def corps_kit(main, c):
    """Le contenu d'une page récente : chaque section est refaite, les claires qui se suivent forment une seule feuille."""
    f = c['f']; morceaux = []
    for sec in main.find_all('section', recursive=False):
        k = sec.get('class', []); i = sec.get('id', '')
        if 'hero' in k: morceaux.append(('nu', ouverture_kit(sec, c))); continue
        if 'prose-sec' in k and f == 'contact.html': morceaux.append(('nuit', sec_contact1(sec, c))); continue
        if 'prose-sec' in k:  # textes légaux et remerciement
            p = sec.select_one('.prose'); titre = dedans(p.h1); p.h1.decompose()
            if p.select_one('[data-texte]'):  # réglage des visites : le script de la page change le titre et le texte
                boutons(p); [x.attrs.pop('class', None) for x in p.select('.t-lead')]; morceaux.append(('nuit', simple(titre).replace(' data-mots', ' data-titre'))); morceaux.append(('creme', f'<div class="mz-sec mz-loi"><div class="mz-in"><div class="mz-prose mz-texte">{dedans(p)}</div></div></div>')); continue
            if sec.has_attr('data-form-sent') or f in ERREURS:
                boutons(p); [x.attrs.pop('class', None) for x in p.select('a.link')]; ps = p.select('p')
                morceaux.append(('nu', f'<section class="mz-fin mz-merci" aria-labelledby="hero-h"{" data-form-sent" if f not in ERREURS else ""}><div class="mz-fin__ph" aria-hidden="true">{film_img("2070", c["r"], extra=" fetchpriority=" + chr(34) + "high" + chr(34))}</div><h1 id="hero-h" data-mots>{titre}</h1>' + ''.join(f'<p class="mz-rv" style="--d:{j * .1:.1f}s">{dedans(x)}</p>' for j, x in enumerate(ps)) + f'<div class="mz-btns btn-row mz-rv" style="--d:.2s">{dedans(p.select_one(".mz-btns"))}</div></section>')); continue
            [x.attrs.pop('class', None) for x in p.select('a.link')]; morceaux.append(('nuit', simple(titre))); morceaux.append(('creme', f'<div class="mz-sec mz-loi"><div class="mz-in"><div class="mz-prose mz-texte">{dedans(p)}</div></div></div>')); continue
        if i == 'contact' and f == 'contact.html': morceaux.append(('nu', sec_contact2(sec, c))); continue
        if i == 'audit' and not sec.select_one('.section-head--split'): raise SystemExit('audit inattendu : ' + f)
        if i == 'reponses' or i == 'questions':  # les questions s'ouvrent une par une, sur fond clair
            q = F(str(sec)); questions(q); h = q.h2; l = q.select_one('a.link'); lien_ = f'<p><a class="mz-lien" href="{l["href"]}">{dedans(l)}{FLECHE}</a></p>' if l and 'mz-questions' not in str(l.parent) else ''
            nom = f' aria-labelledby="{h["id"]}"' if h.get('id') else f' aria-label="{sec["aria-label"]}"'
            morceaux.append(('creme', f'<section class="mz-sec" id="{i}"{nom}><div class="mz-in mz-faq"><div class="mz-faq__t"><h2{f" id={chr(34)}{h[chr(105) + chr(100)]}{chr(34)}" if h.get("id") else ""} data-mots>{dedans(h)}</h2>{lien_}</div>{"".join(str(x) for x in q.select(".mz-questions"))}</div></section>')); continue
        t = SUR_MESURE.get(i, generique)(sec, c); genre = 'nu' if i == 'audit' else 'creme' if 'surface' in k and i not in SOMBRES else 'nuit'
        if c['mini'] and i == c['mini']: morceaux.append(('nu', mini_film(c)))
        morceaux.append((genre, t))
    t, feuille = '', []
    for genre, x in morceaux + [('fin', '')]:
        if genre == 'creme': feuille.append(x); continue
        if feuille: t += '<div class="mz-feuille mz-sec--creme">' + '\n'.join(feuille) + '</div>\n'; feuille = []
        t += x + '\n'
    return t


def fin_kit(s, c):
    cta = s.select_one('.closing__cta')
    if not cta: return ''
    l = [(h, MOTS[c['lang']]['cta2'] if x == MOTS[c['lang']]['cta'] else x) for h, x in boutons_de(cta)]
    return scene_fin(dedans(cta.h2), dedans(cta.p), l + [('tel:+33770883162', '07&nbsp;70&nbsp;88&nbsp;31&nbsp;62')], c['r'])


def boutons_de(bloc): return [(a['href'], re.sub(r'<svg.*?</svg>', '', dedans(a), flags=re.S).strip()) for a in bloc.select('a.btn')]


def page(f):
    t = lis(f); lang = 'en' if f.startswith('en/') else 'fr'; r = '../' * f.count('/'); s = soupe(t); ancien = 'site-kit.min.css' not in t
    c = dict(f=f, lang=lang, r=r, mini=None); prog = ''
    if f in COMMUNE_DE: c['mini'] = 'service'
    elif f == 'co-hote-airbnb-le-mans.html': c['mini'] = 'methode'
    elif f == 'gestion-location-courte-duree-le-mans.html': c['mini'] = 'delegue'
    main = F(re.sub(r'<!--(?!\s*(?:TODO|À COMPLÉTER|/?OFFRE DE LANCEMENT)).*?-->', '', t[t.index('<main'):t.index('</main>') + 7], flags=re.S)).main
    if main.article and main.article.select_one('nav.toc'): prog, corps = article(main, c, ancien)
    elif f == 'blog.html': corps = liste_articles(main, c)
    elif f == 'en/blog.html': corps = liste_anglaise(main, c)
    elif main.select_one('.theme'): corps = activites(main, c)
    else: corps = corps_kit(main, c)
    if ancien:
        b = s.select_one('section.cta-sec'); fin = scene_fin(dedans(b.h2), dedans(b.select_one('.cta-band p')), boutons_de(b), r) if b else ''
        autre = s.select_one(f'.lang-sw a[lang={"en" if lang == "fr" else "fr"}]')['href']
    else: fin = fin_kit(s, c); autre = s.select_one('.nav__lang')['href']
    sprite = re.search(r'<svg width="0" height="0"[^>]*>.*?</svg>', t, flags=re.S) if '#i-' in corps else None
    if sprite:  # seulement les pictogrammes utilisés
        u = set(re.findall(r'#(i-[a-z0-9-]+)', corps)); sprite = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + ''.join(x for x in re.findall(r'<symbol.*?</symbol>', sprite.group(0), flags=re.S) if re.search(r'id="([^"]+)"', x).group(1) in u) + '</svg>\n'
    apres = t[t.index('</main>'):]; scripts = ''.join(x + '\n' for x in re.findall(r'<script[^>]*src="[^"]*suivi\.js[^"]*"[^>]*></script>', apres) + re.findall(r'<script>\s*/\* Adresse personnelle.*?</script>', apres, flags=re.S))
    que = f'<script src="{r}assets/que-faire.js" defer></script>\n' if 'dialog' in corps and 'fiche' in corps else ''
    offre = re.search(r'data-offre-fin="[^"]*"', t); milieu = titre_pret(typo_page(f'<main id="contenu">\n{corps}{fin}\n</main>', lang))
    x = f'''<!doctype html>
<html lang="{lang}">
{tete_interieure(t, r)}
<body class="mz mz-int"{' ' + offre.group(0) if offre else ''}>
{sprite or ''}{entete(f, lang, r, autre)}
{prog}{milieu}
{pied(lang, r)}
{rapide(lang)}
<script src="{r}assets/maison.js?v={VERSION}" defer></script>
<script src="{r}assets/interieur.js?v={VERSION}" defer></script>
{que}{scripts}</body>
</html>
'''
    x = liens_locaux(nettoie_tete(x), r, lang); return absolu(x, f) if f in ERREURS else x


def absolu(x, f):
    """Page d'erreur : GitHub la montre à n'importe quelle adresse, ses liens doivent donc partir de la racine du site."""
    def u(h): return h if re.match(r'[a-z]+:|#|/', h) else urljoin('/' + f, h)
    x = re.sub(r'(\s(?:href|src)=")([^"]+)"', lambda m: f'{m.group(1)}{u(m.group(2))}"', x)
    return re.sub(r'(\s(?:imagesrcset|srcset)=")([^"]+)"', lambda m: m.group(1) + ', '.join(' '.join([u(y.split()[0]), *y.split()[1:]]) for y in m.group(2).split(',')) + '"', x)


def toutes():
    n = 0
    for p in sorted(DOCS.rglob('*.html')):
        f = p.relative_to(DOCS).as_posix()
        if f in ('index.html', 'en/index.html') or f in EXCLUES or '<main' not in lis(f): continue
        (SORTIE / f).parent.mkdir(parents=True, exist_ok=True); (SORTIE / f).write_text(page(f), encoding='utf-8'); n += 1
    print('pages intérieures', n)
