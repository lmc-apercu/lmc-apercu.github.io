# page d'accueil animée. Fichier lu par construit.py : les textes, prix, avis et formulaire viennent des pages officielles.
import json, math

# --- le film : la même chambre, de 11 h à 16 h. u = position dans le défilement (1 u = 80 % de la hauteur de l'écran)
FILM_U = 11.3
PAS = [  # identifiant, étiquette fr, étiquette en, début, fin (en u), endroit où mène le repère ; mêmes valeurs que CLES dans accueil.js
    ('depart', 'Départ', 'Check-out', 1.6, 2.7, 2.15), ('linge', 'Linge', 'Linen', 2.7, 4.9, 3.5), ('menage', 'Ménage', 'Cleaning', 4.9, 6.1, 5.45), ('reassort', 'Réassort', 'Restock', 6.1, 7.1, 6.8),
    ('controle', 'Contrôle', 'Check', 7.1, 8.15, 7.85), ('photos', 'Photos', 'Photos', 8.15, 9.75, 9.4), ('arrivee', 'Arrivée', 'Check-in', 9.75, 12, 10.95)]
MENAGES = ['menage', 'linge', 'bienvenue', 'photos', 'arrivee', 'messages', 'soucis']  # gros plans, dans l'ordre de la page Services

COMMUNES = {'Allonnes': (47.9688, .1608), 'Arnage': (47.9300, .1856), 'Changé': (47.9864, .2833), 'Coulaines': (48.0253, .2039), 'La Chapelle-Saint-Aubin': (48.0372, .1561), 'Mulsanne': (47.9111, .2489),
            'Ruaudin': (47.9478, .2656), 'Saint-Saturnin': (48.0597, .1550), 'Sargé-lès-le-Mans': (48.0339, .2397), 'Yvré-l’Évêque': (48.0153, .2694)}
CENTRE = (48.0077, .1984)

H = {
    'fr': dict(h1='Votre Airbnb au Mans, <em>prêt</em> entre chaque voyageur', film_l='Voir une journée de ménage', passer='Passer', defile='Faites défiler', etapes='Les étapes de la journée',
               legende='Images 3D d’illustration.', compte='points vérifiés', fini='Voir les tarifs', fini_u='tarifs.html', exemple='Exemple de message', msg1='Bonjour, le ménage est fini. Voici les photos de votre logement.', msg2='Vos voyageurs peuvent entrer à partir de 16 h. Les clés sont dans la boîte.', soir='14:30',
               bande=['Ménage', 'Linge', 'Messages', 'Boîte à clés', 'Photos', 'Réassort'], manif='Vous gardez votre annonce, vos prix et vos revenus. Je m’occupe de tout le reste : l’arrivée des voyageurs, les messages, le ménage, le linge et les photos.',
               serv_l='Tous les services', serv_u='services.html', opt_h='En option', prec='Service précédent', suiv='Service suivant',
               vrai_s='Et en vrai ?', vrai_h='Une maison dont je m’occupe, à Mulsanne', vrai_p='La chambre du film est en 3D. Ces photos-là montrent une vraie maison : quatre chambres, un jardin et huit couchages, dans un lotissement calme.', vrai_n='Photos retouchées par IA (lumière et linge de lit), publiées avec l’accord de l’hôte.', vrai_l='La conciergerie à Mulsanne',
               prix_h='Sur 100 € de nuits louées, je prends 15 €', prix_p='C’est ma commission : 15 % du prix des nuits. Le reste vous revient. S’y ajoute un forfait ménage et linge à chaque séjour.', prix_u='100 cercles, dont 15 dorés : 15 % pour la conciergerie', prix_vous='pour vous', prix_moi='pour moi', forfait='Forfait ménage et linge, à chaque séjour',
               calc_h='Calculez ce qu’il vous reste', type='Votre logement', nuit='Prix par nuit', nuits='Nuits louées par mois', sejours='Séjours par mois', qui='Qui paie le ménage ?', voy='Mes voyageurs', moi='Moi', reste='Il vous reste', loyers='Nuits louées', com='Commission de 15 %', voytxt='Ménage et linge, payés par vos voyageurs', moitxt='Ménage et linge',
               calc_n='Simulation à partir de vos chiffres, pas une promesse de revenus. Hors frais de plateforme, charges et impôts. Tout est calculé dans votre navigateur : rien n’est envoyé.',
               par_h='Un mois sans commission', par_p='Vous parlez de moi à un autre propriétaire. S’il me confie son logement, je vous offre ma commission pendant un mois sur le vôtre. Ménage et linge non compris.', par_l='Comment ça marche', par_u='tarifs.html#parrainage', tarifs_l='Voir tous les tarifs', tarifs_u='tarifs.html',
               com_h='Quatre étapes pour commencer', minutes='min', environ='environ', cal='Exemple de calendrier', cal_d='Mois avec trois séjours réservés et un ménage entre chaque', cal_l=['Séjour', 'Ménage'], jours='LMMJVSD', fac='Exemple de facture', fac_l=[('1 500 € de nuits louées, à 15 %', '225 €'), ('5 séjours dans un T2, à 70 €', '350 €')], fac_t=('Total', '575 €'),
               carte='Carte des communes autour du Mans', zone_i='Conciergerie Airbnb à', faq_l='Toutes les questions', faq_u='faq.html', h24_s='9 au 13 juin 2027', h24_h='Louer pendant les 24 Heures du Mans', h24_p='Quand ouvrir votre calendrier, comment fixer vos prix et préparer le logement avant la course.', h24_l='Lire le guide', h24_u='blog/louer-son-logement-24-heures-du-mans.html',
               pas1='Votre logement', pas2='Vos coordonnées', continuer='Continuer', retour='Retour', glisse='Glisser'),
    'en': dict(h1='Your Airbnb in Le Mans, <em>ready</em> between every guest', film_l='Watch a changeover day', passer='Skip', defile='Scroll', etapes='The steps of the day',
               legende='3D illustration images.', compte='points checked', fini='See the prices', fini_u='en/pricing.html', exemple='Sample message', msg1='Hello, the cleaning is done. Here are the photos of your property.', msg2='Your guests can check in from 4pm. The keys are in the box.', soir='14:30',
               bande=['Cleaning', 'Linen', 'Messages', 'Key box', 'Photos', 'Restocking'], manif='You keep your listing, your prices and your income. I handle everything else: guest check-in, messages, cleaning, linen and photos.',
               serv_l='All services', serv_u='en/services.html', opt_h='Optional extras', prec='Previous service', suiv='Next service',
               vrai_s='And in real life?', vrai_h='A house I look after, in Mulsanne', vrai_p='The bedroom in the film is 3D. These photos show a real house: four bedrooms, a garden and room for eight guests, on a quiet estate.', vrai_n='Photos retouched with AI (light and bed linen), published with the host’s permission.', vrai_l='',
               prix_h='For every €100 of nights booked, I take €15', prix_p='That is my commission: 15% of the price of the nights. The rest is yours. On top of that comes a cleaning and linen fee for each stay.', prix_u='100 dots, 15 of them gold: 15% for the concierge', prix_vous='for you', prix_moi='for me', forfait='Cleaning and linen fee, for each stay',
               calc_h='Work out what you keep', type='Your property', nuit='Price per night', nuits='Nights booked per month', sejours='Stays per month', qui='Who pays for the cleaning?', voy='My guests', moi='I do', reste='You keep', loyers='Nights booked', com='15% commission', voytxt='Cleaning and linen, paid by your guests', moitxt='Cleaning and linen',
               calc_n='An estimate based on your own figures, not a promise of income. Platform fees, running costs and taxes not included. Everything is worked out in your browser: nothing is sent.',
               par_h='A month with no commission', par_p='You tell another owner about me. If they trust me with their property, I waive my commission on yours for a month. Cleaning and linen not included.', par_l='How it works', par_u='en/pricing.html#parrainage', tarifs_l='See all prices', tarifs_u='en/pricing.html',
               com_h='Four steps to get started', minutes='min', environ='about', cal='Sample calendar', cal_d='A month with three bookings and a clean between each', cal_l=['Stay', 'Cleaning'], jours='MTWTFSS', fac='Sample invoice', fac_l=[('€1,500 of nights booked, at 15%', '€225'), ('5 stays in a 1-bedroom, at €70', '€350')], fac_t=('Total', '€575'),
               carte='Map of the towns around Le Mans', zone_i='Airbnb concierge in', faq_l='All questions', faq_u='en/faq.html', h24_s='9 to 13 June 2027', h24_h='Renting out during the 24 Hours of Le Mans', h24_p='When to open your calendar, how to set your prices and get the property ready before the race.', h24_l='Read the guide', h24_u='en/blog/renting-your-home-24-hours-of-le-mans.html',
               pas1='Your property', pas2='Your details', continuer='Continue', retour='Back', glisse='Drag'),
}
MAISON = {  # photos réelles de la maison de Mulsanne : (légende fr, texte fr, légende en, texte en)
    'jardin': ('Le jardin et la terrasse', 'Maison de Mulsanne vue du jardin, avec sa terrasse et sa table d’extérieur', 'The garden and terrace', 'The Mulsanne house seen from the garden, with its terrace and outdoor table'),
    'sejour': ('Le séjour', 'Séjour avec une grande table en bois et des portes-fenêtres sur le jardin', 'The dining room', 'Dining room with a large wooden table and French windows onto the garden'),
    'cuisine': ('La cuisine', 'Cuisine blanche ouverte, avec un îlot et deux tabourets noirs', 'The kitchen', 'Open white kitchen with an island and two black stools'),
    'salon': ('Le salon', 'Salon de la maison de Mulsanne', 'The living room', 'Living room of the Mulsanne house'),
    'chambre': ('Une chambre', 'Chambre de la maison de Mulsanne', 'A bedroom', 'Bedroom in the Mulsanne house'),
    'chambre-etage': ('Une chambre à l’étage', 'Chambre à l’étage de la maison de Mulsanne', 'A bedroom upstairs', 'Upstairs bedroom in the Mulsanne house'),
}
PHOTOS = {'jardin': (1920, (400, 800, 1200))}  # largeur de la plus grande image et des plus petites ; les autres photos font 1152 points
def img_maison(nom, r, taille, texte):
    """Une photo de la maison de Mulsanne : les photos retouchées de décembre 2026, à la place de celles des pages officielles."""
    l, p = PHOTOS.get(nom, (1152, (400, 800))); b = f'{r}images/maison-mulsanne-{nom}'
    return f'<img src="{b}.webp" srcset="{"".join(f"{b}.w{x}.webp {x}w, " for x in p)}{b}.webp {l}w" sizes="{taille}" alt="{html.escape(texte)}" width="{l}" height="{l * 3 // 4}" loading="lazy" decoding="async">'
COCHE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path pathLength="1" d="M5 12.5l4.6 4.6L19 7.4"/></svg>'


def en_mots(h):
    """Découpe un titre en mots qui montent l'un après l'autre (l'animation est en CSS). Les balises sont gardées."""
    i, dehors = 0, []
    for x in re.split(r'(<[^>]+>|\s+)', h):
        if not x: continue
        if x.startswith('<'): dehors.append(x)
        elif x.isspace(): dehors.append(' ')
        else: dehors.append(f'<span class="mz-m"><span style="--i:{i}">{x}</span></span>'); i += 1
    return ''.join(dehors)


def film_img(nom, r, k='large', extra='', alt=''):
    """Une image fixe du film (n° d'image x 10) : large pour ordinateur, haute pour téléphone."""
    tel = ', '.join(f'{r}images/film/haut-{nom}-{w}.webp {w}w' for w in (720, 1080)); lar = ', '.join(f'{r}images/film/large-{nom}-{w}.webp {w}w' for w in (1280, 1920))
    return f'<picture><source media="(max-aspect-ratio:1/1)" srcset="{tel}" sizes="max(100vw,57vh)" width="1080" height="1920"><img src="{r}images/film/large-{nom}-1280.webp" srcset="{lar}" sizes="max(100vw,178vh)" alt="{alt}" width="1920" height="1080" decoding="async"{extra}></picture>'


def gros_plan(nom, r, alt='', sizes='(max-width:860px) 78vw, 440px', extra=' loading="lazy"'):
    b = f'{r}images/film/gros-{nom}'
    return f'<img src="{b}-800.webp" srcset="{b}-480.webp 480w, {b}-800.webp 800w, {b}-1200.webp 1200w" sizes="{sizes}" alt="{alt}" width="1200" height="1500" decoding="async"{extra}>'


def horloge_h(lang):
    """Heure du film, chiffre par chiffre : chaque colonne défile de 0 à 9."""
    c = '<i>' + ''.join(f'<b>{n}</b>' for n in range(10)) + '</i>'; sep = '<u> h </u>' if lang == 'fr' else '<u>:</u>'
    return f'<div class="mz-heure" aria-hidden="true">{c}{c}{sep}{c}{c}</div>'


def carte(lang, liens, r, loc, ville):
    """Le Mans et les dix communes, placées à leur vraie position (1 km = 34 unités)."""
    K = 34; cx, cy = 236, 292
    def xy(p): return cx + (p[1] - CENTRE[1]) * 111.32 * math.cos(math.radians(48)) * K, cy - (p[0] - CENTRE[0]) * 111.2 * K
    traits, points = '', ''
    for i, a in enumerate(liens):
        n = ville(a); q = next((v for c, v in COMMUNES.items() if c.lower() == n.replace("'", '’').lower()), None)
        if not q: raise SystemExit('commune sans position : ' + n)
        x, y = xy(q); mx, my = (cx + x) / 2, (cy + y) / 2; dx, dy = x - cx, y - cy; s = .16 if i % 2 else -.16
        traits += f'<path pathLength="1" style="--i:{i}" data-c="{i}" d="M{cx} {cy}Q{mx - dy * s:.0f} {my + dx * s:.0f} {x:.0f} {y:.0f}"/>'
        g = x < cx - 20; points += f'<g class="mz-carte__p{" est-a-droite" if x > cx + 60 else ""}" style="--i:{i}" data-c="{i}" transform="translate({x:.0f} {y:.0f})"><circle r="15"/><circle r="5"/><text x="{-14 if g else 14}" y="5" text-anchor="{"end" if g else "start"}">{n}</text></g>'
    return f'''<svg class="mz-carte" viewBox="-78 40 560 640" role="img" aria-label="{H[lang]['carte']}"><g class="mz-carte__r">{''.join(f'<circle cx="{cx}" cy="{cy}" r="{k * K}"/>' for k in (4, 8, 12))}</g><g class="mz-carte__t">{traits}</g>{points}<g class="mz-carte__c" transform="translate({cx} {cy})"><circle r="26"/><circle r="9"/><text x="-38" y="11" text-anchor="end">Le&nbsp;Mans</text></g></svg>'''


def calendrier(t):
    """Un mois d'exemple : trois séjours, un ménage le jour de chaque départ."""
    sej = [(3, 6), (6, 11), (13, 16)]; cases = ''
    for j in range(1, 29):
        c = [];
        for a, b in sej:
            if a <= j < b: c.append('s' + (' d' if j == a else '') + (' f' if j == b - 1 else ''))
        if any(j == b for _, b in sej): c.append('m')
        cases += f'<li class="{" ".join(c)}" style="--i:{j}">{j}</li>'
    return f'<figure class="mz-cal" aria-label="{t["cal_d"]}"><figcaption>{t["cal"]}</figcaption><ol class="mz-cal__j" aria-hidden="true">{"".join(f"<li>{x}</li>" for x in t["jours"])}</ol><ol class="mz-cal__g" aria-hidden="true">{cases}</ol><p aria-hidden="true"><i class="s"></i>{t["cal_l"][0]}<i class="m"></i>{t["cal_l"][1]}</p></figure>'


def film_court(lang, r, t, m, hero, pit, li, pts, reperes):
    """Le début court : le film se joue tout seul en une dizaine de secondes, puis les sept étapes tiennent sur un écran."""
    temps = (P_COURT / 'film-court.json').read_text().strip()
    fini = f'<source media="(prefers-reduced-motion:reduce) and (max-aspect-ratio:1/1)" srcset="{r}images/film/haut-2070-1080.webp" width="1080" height="1920"><source media="(prefers-reduced-motion:reduce)" srcset="{r}images/film/large-2070-1920.webp" width="1920" height="1080">'  # sans animation : la chambre déjà prête
    image = film_img('0000', r, extra=' fetchpriority="high"').replace('<picture>', '<picture>' + fini, 1)
    noms = [dedans(x.h3) for x in li]; noms[4] = ('Contrôle :' if lang == 'fr' else 'Check:') + ' <span class=mz-nb><b data-points>0</b>/20</span><em> points</em>'
    noms = ''.join(f'<span{" class=est-la" if i == 0 else ""}>{x}</span>' for i, x in enumerate(noms))
    mots = dict(pause='Pause', lire='Lire', revoir='Revoir', pause_f='Mettre le film en pause', lire_f='Lire le film', revoir_f='Revoir le film', suite='Voir les 7 étapes') if lang == 'fr' else dict(pause='Pause', lire='Play', revoir='Replay', pause_f='Pause the film', lire_f='Play the film', revoir_f='Replay the film', suite='See the 7 steps')
    icones = '<svg data-i="pause" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4.5v11M13 4.5v11"/></svg><svg data-i="lire" viewBox="0 0 20 20" aria-hidden="true"><path d="M6.5 4.2l9 5.8-9 5.8z"/></svg><svg data-i="revoir" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10a6 6 0 1 0 1.9-4.4M4 3.4v3h3"/></svg>'
    h1 = re.sub(r'(<span class="mz-m"><span style="--i:\d+">(?:au|Le)</span></span> <span class="mz-m"><span style="--i:\d+">Mans,</span></span>)', r'<span class="mz-nb">\1</span>', en_mots(t['h1'])); assert 'mz-nb' in h1  # « au Mans » reste sur la même ligne
    def heure(x): return re.sub(r'^(\d+)\s*h\s*(\d+)$', r'\1<u> h </u>\2', dedans(x.time))
    etapes = ''.join(f'<li class="mz-rv" id="etape-{p[0]}" style="--d:{i % 4 * .09:.2f}s"><time>{heure(x)}</time><h3>{dedans(x.h3)}</h3><p>{dedans(x.p).replace("check-list", "<span class=mz-nb>check-list</span>")}</p></li>' for i, (p, x) in enumerate(zip(PAS, li)))
    return f'''  <section class="mz-bref" id="film" aria-labelledby="titre" data-dossier="{r}images/film/" data-v="{VERSION}" data-temps='{temps}'>
    <div class="mz-bref__scene">
      <div class="mz-bref__image"><div class="mz-film__cadre">{image}<video muted playsinline preload="none" disablepictureinpicture disableremoteplayback tabindex="-1" aria-hidden="true"></video><div class="mz-film__net" aria-hidden="true"></div><div class="mz-film__points" aria-hidden="true">{pts}</div></div><div class="mz-bref__voile"></div><div class="mz-film__eclair"></div></div>
      <div class="mz-bref__t">
        <p class="mz-sur">{dedans(hero.select_one('.hero-notice'))}</p>
        <h1 id="titre">{h1}</h1>
      </div>
      <div class="mz-bref__p">
        <p>{dedans(hero.select_one('.hero__lead')).replace('je m’occupe', 'je&nbsp;m’occupe')}</p>
        <div class="mz-btns"><a class="mz-btn mz-btn--plein" href="#contact">{m['cta2']}</a><a class="mz-btn mz-bref__suite" href="#pit-stop">{mots['suite']}</a></div>
      </div>
      <div class="mz-bref__msg" aria-hidden="true"><img src="{r}images/logo-icone.svg" alt="" width="42" height="42"><p><small>{t['exemple']}</small>{t['msg1']}</p><img class="mz-bref__ph" src="{r}images/film/haut-1770-720.webp" alt="" width="64" height="64" loading="lazy"></div>
      <div class="mz-bref__lect">{horloge_h(lang)}<p class="mz-bref__nom" aria-hidden="true">{noms}</p><button class="mz-bref__b" type="button" data-etat="pause" aria-label="{mots['pause_f']}" data-pause="{mots['pause']}" data-lire="{mots['lire']}" data-revoir="{mots['revoir']}" data-pause-film="{mots['pause_f']}" data-lire-film="{mots['lire_f']}" data-revoir-film="{mots['revoir_f']}">{icones}<span>{mots['pause']}</span></button></div>
      <nav class="mz-bref__temps" aria-label="{t['etapes']}">{reperes}</nav>
    </div>
  </section>

  <section class="mz-sec mz-jour" id="pit-stop" aria-labelledby="jour-h"><div class="mz-in">
    <div class="mz-jour__t"><h2 id="jour-h" data-mots>{dedans(pit.h2)}</h2><p class="mz-chapo mz-rv">{dedans(pit.select_one('.t-lead'))}</p></div>
    <ol class="mz-jour__l">{etapes}<li class="mz-jour__fin mz-rv" style="--d:.27s"><div class="mz-btns"><a class="mz-btn mz-btn--plein" href="#contact">{m['cta2']}</a><a class="mz-btn" href="{r}{t['fini_u']}">{t['fini']}</a></div></li></ol>
    <p class="mz-note">{t['legende']} {dedans(pit.select_one('.tl__note'))}</p>
  </div></section>'''


def accueil(lang):
    f = 'index.html' if lang == 'fr' else 'en/index.html'; r = '' if lang == 'fr' else '../'; brut = lis(f); s = soupe(brut); t = H[lang]; m = MOTS[lang]
    if lang == 'fr':  # légendes et textes alternatifs des photos : ceux de la page Mulsanne
        for fig in soupe(lis('conciergerie-mulsanne.html')).select('#maison figure.tile'):
            nom = re.search(r'maison-mulsanne-([a-z-]+)-1200', fig.img['src']).group(1); MAISON[nom] = (dedans(fig.figcaption), fig.img['alt'], *MAISON[nom][2:])
    k = 0 if lang == 'fr' else 2
    def loc(h): return h if re.match(r'https?:|mailto:|tel:', h) else r + re.sub(r'^(\.\./)+', '', h)
    hero, pit = s.select_one('.hero--film'), s.select_one('#pit-stop')

    # ---- film
    li = pit.select('.tl__i'); assert len(li) == len(PAS)
    pas = ''
    for (ident, *_), x, (_, _, _, a, b, _) in zip(PAS, li, PAS):
        plus = f'<p class="mz-film__compte" aria-hidden="true"><b data-points>0</b><span>/20 {t["compte"]}</span></p>' if ident == 'controle' else ''
        if ident == 'arrivee': plus = f'<div class="mz-btns"><a class="mz-btn mz-btn--plein" href="#contact">{m["cta2"]}</a><a class="mz-btn" href="{r}{t["fini_u"]}">{t["fini"]}</a></div>'
        pas += f'<li data-a="{a}" data-b="{b}"><time>{dedans(x.time)}</time><h3>{dedans(x.h3)}</h3><p>{dedans(x.p).replace("check-list", "<span class=mz-nb>check-list</span>")}</p>{plus}</li>'
    reperes = ''.join(f'<a href="#etape-{p[0]}" data-a="{p[3]}" data-b="{min(p[4], FILM_U)}"><i></i><span>{p[1] if lang == "fr" else p[2]}</span></a>' for p in PAS)
    ancres = '<i class="mz-film__ancre" id="pit-stop" style="--u:1.22"></i>' + ''.join(f'<i class="mz-film__ancre" id="etape-{p[0]}" style="--u:{p[5]}"></i>' for p in PAS)
    points = json.loads((ICI / 'points.json').read_text()); pts = ''.join(f'<i style="--x:{a[0]};--y:{a[1]};--hx:{b[0]};--hy:{b[1]}">{COCHE}</i>' for a, b in zip(points['large'], points['haut']))
    vignettes = ''.join(f'<span class="mz-tel__p" style="--i:{i}">{gros_plan(n, r, sizes="120px")}</span>' for i, n in enumerate(('linge', 'bienvenue', 'accueil')))
    tel = f'''<div class="mz-tel" aria-hidden="true"><div class="mz-tel__e"><div class="mz-tel__t"><img src="{r}images/logo-icone.svg" alt="" width="34" height="34"><b>Le&nbsp;Mans Conciergerie</b><small>{t['exemple']}</small></div>
        <p class="mz-tel__b">{t['msg1']}</p><span class="mz-tel__photo"></span><div class="mz-tel__g">{vignettes}</div><p class="mz-tel__b">{t['msg2']}</p></div></div>'''

    # ---- services : la liste de la page Services
    sv = soupe(lis('services.html' if lang == 'fr' else 'en/services.html')).select_one('#je'); rows = sv.select('.rows>li'); assert len(rows) == len(MENAGES)
    cartes = ''.join(f'<li class="mz-serv__c"><article><div class="mz-serv__i">{gros_plan(n, r)}</div><div class="mz-serv__t"><h3>{dedans(x.select_one(".rows__name"))}</h3><p>{dedans(x.p)}</p></div></article></li>' for n, x in zip(MENAGES, rows))
    opt = s.select_one('#tarifs .plan-opts__t'); opt_p = dedans(opt.find_next('p'))
    opt_t = dedans(opt)
    serv_p = dedans(soupe(lis('services.html' if lang == 'fr' else 'en/services.html')).select_one('main h1').find_next('p'))

    # ---- contrat, prix, offres
    contrat = ''.join(f'<li class="mz-rv">{COCHE}<h3>{dedans(x.h4)}</h3><p>{dedans(x.p)}</p></li>' for x in s.select('.eng li'))
    prix = ''.join(f'<li class="mz-rv" style="--d:{i * .07:.2f}s"><span>{dedans(x.select_one(".rows__name"))}</span><b>{dedans(x.select_one(".rows__value")).replace("sur devis", "Devis").replace("on quote", "Quote")}</b></li>' for i, x in enumerate(s.select('#tarifs .rows--spec li')))
    note_prix = dedans(s.select('#tarifs .t-small.muted')[1])
    fond = s.select_one('[data-offre-lancement]'); ft = dedans(fond.b); fp = re.sub(r'^\s*<b>.*?</b>\s*', '', dedans(fond)); fp = fp[0].upper() + fp[1:]
    def gliss(nom, label, mini, maxi, saut, val): return f'<div class="mz-gliss"><label for="c-{nom}">{label} <output for="c-{nom}" data-k="{nom}">{val}</output></label><input type="range" id="c-{nom}" name="{nom}" min="{mini}" max="{maxi}" step="{saut}" value="{val}"></div>'
    types = ''.join(f'<label><input type="radio" name="type" value="{v}"{" checked" if v == 70 else ""}><span>{n}</span></label>' for v, n in ((55, 'Studio'), (70, 'T2' if lang == 'fr' else '1 bedroom'), (90, 'T3' if lang == 'fr' else '2 bedrooms')))
    ronds = '<i></i>' * 100

    # ---- avant / après de la photo d'annonce
    cmp_ = pit.select_one('.cmp'); im = cmp_.select('img'); mots = [dedans(x) for x in cmp_.select('.cmp__tag')]
    def image(i): return f'<img src="{loc(i["src"])}" alt="{html.escape(i["alt"])}" width="{i["width"]}" height="{i["height"]}" loading="lazy" decoding="async"' + (' srcset="' + ', '.join(loc(x.strip()) for x in i['srcset'].split(',')) + '" sizes="(max-width:860px) 88vw, 560px"' if i.get('srcset') else '') + '>'
    curseur = f'''<figure class="mz-cmp"><div class="mz-cmp__cadre" data-curseur="{t['glisse']}">{image(im[0])}<div class="mz-cmp__avant">{image(im[1])}</div><span class="mz-cmp__mot">{mots[0]}</span><span class="mz-cmp__mot mz-cmp__mot--d">{mots[1]}</span><span class="mz-cmp__trait" aria-hidden="true"><i>{COTES}</i></span><input type="range" min="0" max="100" value="50" aria-label="{cmp_.select_one('input')['aria-label']}"></div><figcaption>{dedans(pit.figcaption)}</figcaption></figure>'''

    # ---- la vraie maison et les avis
    def photo_m(nom, taille, cl=''): return f'<figure class="{cl}">{img_maison(nom, r, taille, MAISON[nom][k + 1])}<figcaption>{MAISON[nom][k]}</figcaption></figure>'
    rang = ''.join(photo_m(n, '(max-width:860px) 78vw, 520px') for n in ('sejour', 'cuisine', 'salon', 'chambre', 'chambre-etage'))
    lien_vrai = f' <a class="mz-lien" href="{r}conciergerie-mulsanne.html">{t["vrai_l"]}{FLECHE}</a>' if t['vrai_l'] else ''
    avis = s.select_one('#avis'); bloc_avis = ''
    if avis:
        av = ''.join(f'<li class="mz-avis__c" style="--i:{i}"><figure><p class="mz-etoiles" role="img" aria-label="{c.select_one(".rv-card__stars")["aria-label"]}">★★★★★</p><blockquote>{dedans(c.blockquote)}</blockquote><figcaption><b>{dedans(c.figcaption.b)}</b>, {"avis laissé sur Airbnb" + (", traduit par Airbnb" if c.select_one(".rv-card__tr") else "") if lang == "fr" else "review left on Airbnb" + (", translated by Airbnb" if c.select_one(".rv-card__tr") else "")}</figcaption></figure></li>' for i, c in enumerate(avis.select('.rv-card')))
        bloc_avis = f'''
  <section class="mz-sec mz-sec--creme mz-avis" id="avis" aria-labelledby="avis-h"><div class="mz-in mz-avis__in">
    <div class="mz-avis__t"><h2 id="avis-h" data-mots>{dedans(avis.h2)}</h2><p class="mz-chapo mz-rv">{dedans(avis.select_one(".t-lead"))}</p></div>
    <ol class="mz-avis__l">{av}</ol>
  </div></section>
'''
    # ---- quatre étapes, chacune avec son image
    com = s.select_one('#commencer'); com_l = re.sub(r'^(Quatre étapes, |Four steps, with )', '', dedans(com.select_one('.t-lead'))); com_l = com_l[0].upper() + com_l[1:]  # le titre dit déjà « quatre étapes »
    cadran = f'''<div class="mz-cadran" aria-hidden="true"><svg viewBox="0 0 240 240"><circle cx="120" cy="120" r="104"/><circle class="mz-cadran__q" pathLength="1" cx="120" cy="120" r="104"/><g>{''.join(f'<line x1="120" y1="28" x2="120" y2="{40 if i % 3 else 46}" transform="rotate({i * 30} 120 120)"/>' for i in range(12))}</g></svg><p><small>{t['environ']}</small><b data-compte="45">45</b><span>{t['minutes']}</span></p></div>'''
    facture = f'''<figure class="mz-fac"><figcaption>{t['fac']}</figcaption><img src="{r}images/logo-lm-horizontal.svg" alt="" width="128" height="48" loading="lazy"><dl>{''.join(f'<div style="--i:{i}"><dt>{a}</dt><dd>{b}</dd></div>' for i, (a, b) in enumerate(t['fac_l'] + [t['fac_t']]))}</dl></figure>'''
    visuels = [cadran, curseur, calendrier(t), facture]
    etapes = ''.join(f'<li class="mz-etape"><div class="mz-etape__t"><b class="mz-etape__n" aria-hidden="true">{i + 1}</b><small class="mz-sur">{x.select_one(".start__when").get_text(" ", strip=True)[2:]}</small><h3>{dedans(x.h3)}</h3><p>{dedans(x.select("p")[1])}</p></div><div class="mz-etape__v">{visuels[i]}</div></li>' for i, x in enumerate(com.select('.start__i')))
    # ---- communes, questions, contact
    zone = s.select_one('#zone'); liens = zone.select('.zone-list a')
    def ville(a): return re.sub(r'^.*? (?:à|in) ', '', dedans(a), count=1)
    lc = [a for a in liens if 'conciergerie-' in a['href']]
    communes = ''.join(f'<li><a href="{loc(a["href"])}" data-c="{i}"{" hreflang=fr" if lang == "en" else ""}>{ville(a)}{FLECHE}</a></li>' for i, a in enumerate(lc))
    plus = ''.join(f'<a class="mz-lien" href="{loc(a["href"])}"{" hreflang=fr" if lang == "en" else ""}>{dedans(a)}{FLECHE}</a>' for a in liens if 'conciergerie-' not in a['href'])
    faq = s.select_one('#faq'); questions = ''.join(f'<details class="mz-rv"><summary>{dedans(q.h3)}</summary><p>{dedans(q.p)}</p></details>' for q in faq.select('.faq__item'))
    con = s.select_one('#contact'); coord = ''.join(f'<div><dt>{dedans(x.select_one(".rows__name"))}</dt><dd>' + re.sub(r'\sclass="link"', '', dedans(x.select_one('.rows__value'))) + '</dd></div>' for x in con.select('.rows--spec li'))
    i0 = brut.index('<form class="form'); form = brut[i0:brut.index('</form>', i0) + 7]
    form = re.sub(r'<form class="form[^"]*"', f'<form class="form mz-rv" data-pas1="{t["pas1"]}" data-pas2="{t["pas2"]}" data-continuer="{t["continuer"]}" data-retour="{t["retour"]}"', form).replace('class="btn btn--primary"', 'class="mz-btn mz-btn--plein"').replace('class="link" ', '').replace(' class="link"', '')
    bande = ''.join(f'<span>{x}</span><svg viewBox="0 0 20 20"><path d="M10 0l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/></svg>' for x in t['bande'])

    if COURT: film = film_court(lang, r, t, m, hero, pit, li, pts, reperes)
    else: film = f'''  <section class="mz-film" id="film" aria-labelledby="titre" style="--U:{FILM_U}" data-dossier="{r}images/film/" data-v="{VERSION}">
    <div class="mz-film__scene">
      <div class="mz-film__fenetre"><div class="mz-film__cadre">{film_img('0000', r, extra=' fetchpriority="high"')}<canvas aria-hidden="true"></canvas><div class="mz-film__net" aria-hidden="true"></div><div class="mz-film__points" aria-hidden="true">{pts}</div></div></div>
      <div class="mz-film__voile" aria-hidden="true"></div>
      {tel}
      <div class="mz-film__eclair" aria-hidden="true"></div>
      <div class="mz-film__intro">
        <p class="mz-sur">{dedans(hero.select_one('.hero-notice'))}</p>
        <h1 id="titre">{en_mots(t['h1'])}</h1>
        <p class="mz-film__txt">{dedans(hero.select_one('.hero__lead'))}</p>
        <div class="mz-btns"><a class="mz-btn mz-btn--plein" href="#contact">{m['cta2']}</a></div>
        <a class="mz-film__defile" href="#etape-depart"><i aria-hidden="true"></i>{t['film_l']}{BAS}</a>
      </div>
      <div class="mz-film__journee">
        <div class="mz-film__titre"><h2>{dedans(pit.h2)}</h2><p>{dedans(pit.select_one('.t-lead'))}</p></div>
        {horloge_h(lang)}
        <ol class="mz-film__pas">{pas}</ol>
      </div>
      <div class="mz-film__bas"><p class="mz-film__legende">{t['legende']} {dedans(pit.select_one('.tl__note'))}</p><nav class="mz-film__temps" aria-label="{t['etapes']}">{reperes}</nav><a class="mz-film__passer" href="#gardez">{t['passer']}{BAS}</a></div>
    </div>
    {ancres}
  </section>'''

    corps = f'''<div class="mz-prog" aria-hidden="true"></div>
<main id="contenu">
{film}

  <div class="mz-bande" aria-hidden="true"><div class="mz-bande__r">{bande * 4}</div><div class="mz-bande__r mz-bande__r--vide">{bande * 4}</div></div>

  <section class="mz-sec mz-sec--creme mz-gardez" id="gardez" aria-labelledby="eng-h"><div class="mz-in">
    <p class="mz-manif">{t['manif']}</p>
    <div class="mz-contrat"><h2 id="eng-h" data-mots>{dedans(s.select_one('#gar-h'))}</h2><ul>{contrat}</ul></div>
  </div></section>

  <section class="mz-serv" id="services" aria-labelledby="serv-h"><div class="mz-serv__s">
    <div class="mz-serv__h"><h2 id="serv-h" data-mots>{dedans(sv.h2)}</h2><p class="mz-chapo mz-rv">{serv_p}</p><div class="mz-serv__f"><button type="button" data-sens="-1" aria-label="{t['prec']}">{FLECHE}</button><button type="button" data-sens="1" aria-label="{t['suiv']}">{FLECHE}</button></div></div>
    <ol class="mz-serv__l">{cartes}<li class="mz-serv__c mz-serv__c--plus"><article><h3>{opt_t}</h3><p>{opt_p}</p><a class="mz-btn" href="{r}{t['serv_u']}">{t['serv_l']}{FLECHE}</a></article></li></ol>
    <div class="mz-serv__b" aria-hidden="true"><i></i></div>
  </div></section>

  <section class="mz-sec mz-tarif" id="tarifs" aria-labelledby="tarifs-h"><div class="mz-in">
    <div class="mz-tarif__h">
      <div class="mz-tarif__t"><p class="mz-tarif__n" aria-hidden="true"><b data-compte="15">15</b>&nbsp;%</p><h2 id="tarifs-h" data-mots>{t['prix_h']}</h2><p class="mz-chapo mz-rv">{t['prix_p']}</p></div>
      <div class="mz-cent" role="img" aria-label="{t['prix_u']}"><div aria-hidden="true">{ronds}</div><p aria-hidden="true"><span><b>{"85 €" if lang == "fr" else "€85"}</b>{t['prix_vous']}</span><span><b>{"15 €" if lang == "fr" else "€15"}</b>{t['prix_moi']}</span></p></div>
    </div>
    <div class="mz-forfait"><p class="mz-sur">{t['forfait']}</p><ul>{prix}</ul><p class="mz-note">{note_prix} <a class="mz-lien" href="{r}{t['tarifs_u']}">{t['tarifs_l']}</a></p></div>
    <form class="mz-calc mz-rv" id="calcul" data-mz-calc data-voyageurs="{t['voytxt']}" data-moi="{t['moitxt']}">
      <h3>{t['calc_h']}</h3>
      <div>
        <fieldset><legend>{t['type']}</legend><div class="mz-seg">{types}</div></fieldset>
        {gliss('prix', t['nuit'], 30, 250, 5, 70)}{gliss('nuits', t['nuits'], 0, 30, 1, 15)}{gliss('sejours', t['sejours'], 0, 15, 1, 5)}
        <fieldset><legend>{t['qui']}</legend><div class="mz-seg"><label><input type="radio" name="menage" value="voyageurs" checked><span>{t['voy']}</span></label><label><input type="radio" name="menage" value="moi"><span>{t['moi']}</span></label></div></fieldset>
      </div>
      <div class="mz-calc__res" aria-live="polite">{t['reste']}<strong class="mz-total" data-k="reste">{"892 €" if lang == "fr" else "€892"}</strong>
        <div class="mz-barre" aria-hidden="true"><i></i><i></i><i></i></div>
        <dl class="mz-compte"><div><dt>{t['loyers']}</dt><dd data-k="loyers">{"1 050 €" if lang == "fr" else "€1,050"}</dd></div><div><dt>{t['com']}</dt><dd data-k="com">{"− 158 €" if lang == "fr" else "− €158"}</dd></div><div><dt data-k="mentexte">{t['voytxt']}</dt><dd data-k="men">{"350 €" if lang == "fr" else "€350"}</dd></div></dl>
        <p class="mz-note">{t['calc_n']}</p></div>
    </form>
    <div class="mz-offres"><!-- OFFRE DE LANCEMENT : retirée automatiquement après la date « data-offre-fin » de la balise body --><div class="mz-offre mz-rv" data-offre-lancement data-incline><h3>{ft}</h3><p>{fp}</p></div><div class="mz-offre mz-rv" data-incline style="--d:.1s"><h3>{t['par_h']}</h3><p>{t['par_p']}</p><a class="mz-lien" href="{r}{t['par_u']}">{t['par_l']}{FLECHE}</a></div></div>
  </div></section>

  <section class="mz-vraie" id="maison" aria-labelledby="maison-h">
    <div class="mz-vraie__g"><div class="mz-vraie__s">{photo_m('jardin', 'max(100vw, 134vh)', 'mz-vraie__f')}<div class="mz-vraie__t"><p class="mz-sur">{t['vrai_s']}</p><h2 id="maison-h" data-mots>{t['vrai_h']}</h2><p>{t['vrai_p']}</p></div></div></div>
    <div class="mz-vraie__r"><div class="mz-vraie__l">{rang}</div></div>
    <p class="mz-note mz-vraie__n">{t['vrai_n']}{lien_vrai}</p>
  </section>
{bloc_avis}
  <section class="mz-sec mz-etapes" id="commencer" aria-labelledby="com-h"><div class="mz-in">
    <div class="mz-tete"><h2 id="com-h" data-mots>{t['com_h']}</h2><p class="mz-chapo mz-rv">{com_l}</p></div>
    <ol class="mz-etapes__l">{etapes}</ol>
  </div></section>

  <section class="mz-h24" aria-labelledby="h24-h"><canvas aria-hidden="true"></canvas><div class="mz-in"><p class="mz-sur mz-rv">{t['h24_s']}</p><h2 id="h24-h" data-mots>{t['h24_h']}</h2><p class="mz-chapo mz-rv">{t['h24_p']}</p><a class="mz-btn mz-rv" href="{r}{t['h24_u']}">{t['h24_l']}{FLECHE}</a></div></section>

  <section class="mz-sec mz-zone" id="zone" aria-labelledby="zone-h"><div class="mz-in mz-lieux">
    <div><h2 id="zone-h" data-mots>{dedans(zone.h2)}</h2><p class="mz-chapo mz-rv">{dedans(zone.select_one('.t-lead'))}</p><small class="mz-sur">{t['zone_i']}</small><ul>{communes}</ul><div class="mz-lieux__plus">{plus}</div></div>
    <div class="mz-lieux__c">{carte(lang, lc, r, loc, ville)}</div>
  </div></section>

  <section class="mz-sec mz-sec--creme" id="faq" aria-labelledby="faq-h"><div class="mz-in mz-faq">
    <div class="mz-faq__t"><h2 id="faq-h" data-mots>{dedans(faq.h2)}</h2><p><a class="mz-lien" href="{r}{t['faq_u']}">{t['faq_l']}{FLECHE}</a></p></div>
    <div class="mz-questions">{questions}</div>
  </div></section>

  <section class="mz-contact" id="contact" aria-labelledby="contact-h">
    <div class="mz-contact__ph" aria-hidden="true">{film_img('2070', r, extra=' loading="lazy"')}</div>
    <div class="mz-in mz-contact__in"><div><h2 id="contact-h" data-mots>{dedans(con.h2)}</h2><p class="mz-contact__txt mz-rv">{dedans(con.select_one('.t-lead'))}</p><dl class="mz-coord mz-rv">{coord}</dl></div>
    {form}</div>
  </section>
</main>'''
    tete = brut[:brut.index('</head>')]
    for motif in (r'<link rel="preload" as="image"[^>]*>\n?', r'<link rel="preload"[^>]*as="font"[^>]*>\n?', r'<link rel="stylesheet" href="[^"]*site-kit[^"]*">\n?', r'<style>.*?</style>\n?', r"<script>document\.documentElement.*?</script>\n?", r'<link rel="modulepreload"[^>]*>', r'<!-- type: service.*?-->\n?'):
        tete = re.sub(motif, '', tete, flags=re.S)
    tete = re.sub(r'<html[^>]*>', f'<html lang="{lang}">', tete); tete = re.sub(r'<meta name="theme-color"[^>]*>', '<meta name="theme-color" content="#0b111d">\n<meta name="color-scheme" content="dark">', tete)
    tete = nettoie_tete(tete) + f'''<link rel="preload" href="{r}assets/fonts/newsreader-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/maison.css?v={VERSION}">
<link rel="stylesheet" href="{r}assets/accueil.css?v={VERSION}">
{MARQUE_JS}
</head>'''
    autre = 'en/index.html' if lang == 'fr' else '../index.html'
    fin = '' if APERCU else f'<script src="{r}assets/suivi.js" defer></script>\n'
    page = f'''{tete}
<body class="mz mz-home" data-offre-fin="2027-03-31">
{entete(f, lang, r, autre)}
{typo(corps, lang)}
{pied(lang, r)}
{rapide(lang)}
<script src="{r}assets/maison.js?v={VERSION}" defer></script>
<script src="{r}assets/accueil.js?v={VERSION}" defer></script>
{fin}</body>
</html>
'''
    return f, liens_locaux(page, r, lang)
