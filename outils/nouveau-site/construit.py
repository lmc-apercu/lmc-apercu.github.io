#!/usr/bin/env python3
"""Nouveau design « la visite de la maison » : fabrique le site complet à partir des pages officielles.

    python3 construit.py <docs du site officiel> <dossier de sortie> [--officiel]

Les textes, les prix, les avis et le formulaire viennent des pages officielles : ils ne sont écrits qu'à un seul endroit.
Sans --officiel, on fabrique un aperçu : pages non indexées, sans mesure d'audience, liens qui restent dans l'aperçu."""
import html, os, re, shutil, sys
from pathlib import Path
from bs4 import BeautifulSoup

ICI = Path(__file__).resolve().parent
DOCS, SORTIE = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
APERCU = '--officiel' not in sys.argv
ADRESSE = 'https://lmc-apercu.github.io/nouveau-site/'  # où l'aperçu est publié
SITE = 'https://lemansconciergerie.fr/'
TRAVAIL, DEJA = ICI.parent / 'sortie', ICI.parent.parent / 'nouveau-site'  # photos et police préparées : dossier de travail, sinon l'aperçu déjà publié
P_OUVERTURE, P_VISITE, P_FONTES = (TRAVAIL / 'hero', TRAVAIL / 'visite', TRAVAIL / 'fonts') if TRAVAIL.exists() else (DEJA / 'images/ouverture', DEJA / 'images/visite', DEJA / 'assets/fonts')
VERSION = '1'

FLECHE = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 10h13M11.5 5l5 5-5 5"/></svg>'
BAS = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3.5v13M5 11.5l5 5 5-5"/></svg>'
COTES = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/></svg>'

NAV = {
    'fr': [('tarifs.html', 'Tarifs'), ('services.html', 'Services'), ('qui-suis-je.html', 'Qui suis-je'), ('faq.html', 'Questions'), ('que-faire-au-mans.html', 'Le Mans'), ('blog.html', 'Blog')],
    'en': [('en/pricing.html', 'Pricing'), ('en/services.html', 'Services'), ('en/about.html', 'About'), ('en/faq.html', 'Questions'), ('en/things-to-do-in-le-mans.html', 'Le Mans'), ('en/blog.html', 'Blog')],
}
MOTS = {
    'fr': dict(saut='Aller au contenu', nav='Menu principal', logo='Le Mans Conciergerie, accueil', ouvre='Ouvrir le menu', ferme='Fermer le menu', cta='Audit gratuit', cta2='Demander mon audit gratuit',
               accueil='index.html', autre='EN', autrelang='en', autrenom='English version', tel='Appeler le 07 70 88 31 62', pied='Pied de page'),
    'en': dict(saut='Skip to content', nav='Main menu', logo='Le Mans Conciergerie, home', ouvre='Open the menu', ferme='Close the menu', cta='Free audit', cta2='Request my free audit',
               accueil='en/index.html', autre='FR', autrelang='fr', autrenom='Version française', tel='Call 07 70 88 31 62', pied='Footer'),
}


def lis(f): return (DOCS / f).read_text(encoding='utf-8')
def soupe(t): return BeautifulSoup(t, 'lxml')
def dedans(e): return e.decode_contents().strip() if e else ''


def typo(t, lang):
    """Espaces insécables avant : ; ? ! € % en français, hors des balises."""
    if lang != 'fr': return t
    def morceau(m):
        s = m.group(0)
        if s.startswith('<'): return s
        s = re.sub(r"(?<=\w)'(?=\w)", '’', s)
        s = re.sub(r'\b([Ll]e|[Aa]u|[Dd]u) (?=Mans\b)', '\\1\u00a0', s)
        s = re.sub(r'(?<=\d) (?=(?:h|min|km|mois|points|jours|ménages|premiers|étapes|T\d)\b)', '\u00a0', s)
        return re.sub(r'[ \u202f](?=[:;?!€%»])', '\u00a0', re.sub(r'(?<=«) ', '\u00a0', s))
    return re.sub(r'<[^>]*>|[^<]+', morceau, t)


# ---------------------------------------------------------------- éléments communs
def reseaux_svg():
    s = soupe(lis('index.html')); return [(a['href'], a['aria-label'], str(a.find('svg'))) for a in s.select('ul.reseaux a')]
def rapide_svg():
    s = soupe(lis('index.html')); return [str(x.find('svg')) for x in s.select('nav.qc a')]
RESEAUX, RAPIDE = reseaux_svg(), rapide_svg()


def entete(fichier, lang, r, autre):
    m = MOTS[lang]
    liens = ''.join(f'<a href="{r}{h}" style="--i:{i}"' + (' aria-current="page"' if h == fichier else '') + f'>{n}</a>' for i, (h, n) in enumerate(NAV[lang]))
    return f'''<a class="mz-saut" href="#contenu">{m['saut']}</a>
<header class="mz-nav">
  <a class="mz-logo" href="{r}{m['accueil']}"><img src="{r}images/logo-lm-horizontal-clair.svg" alt="{m['logo']}" width="128" height="48"></a>
  <nav class="mz-menu" id="mz-menu" aria-label="{m['nav']}">{liens}<a class="mz-menu__lang" href="{autre}" lang="{m['autrelang']}" hreflang="{m['autrelang']}" aria-label="{m['autrenom']}" style="--i:6">{m['autre']}</a><a class="mz-menu__cta" href="{r}{m['accueil']}#contact" style="--i:7">{m['cta2']}</a><a class="mz-menu__tel" href="tel:+33770883162" style="--i:8">07 70 88 31 62</a></nav>
  <a class="mz-btn mz-nav__cta" href="{r}{m['accueil']}#contact">{m['cta']}</a>
  <button class="mz-burger" type="button" aria-expanded="false" aria-controls="mz-menu" aria-label="{m['ouvre']}" data-ouvre="{m['ouvre']}" data-ferme="{m['ferme']}"><i></i><i></i></button>
</header>'''


def pied(lang, r):
    """Le pied de page officiel, avec les mêmes liens, dans la nouvelle présentation."""
    s = soupe(lis('index.html' if lang == 'fr' else 'en/index.html')).select_one('footer'); m = MOTS[lang]
    def lien(a):
        h = a['href']; h = h if re.match(r'https?:|mailto:|tel:', h) else r + re.sub(r'^(\.\./)+', '', h); return f'<a href="{h}">{dedans(a)}</a>'
    cols = ''.join(f'<div class="mz-pied__col"><p class="mz-pied__t">{dedans(c.select_one(".footer__h"))}</p><ul>' + ''.join(f'<li>{lien(a)}</li>' for a in c.select('a')) + '</ul></div>' for c in s.select('.footer__col'))
    zones = s.select_one('.footer__zones'); credits = s.select_one('.credits')
    # en anglais, les communes mènent aux vraies pages (en français) au lieu de l'accueil
    noms = {dedans(a): a['href'] for a in soupe(lis('index.html')).select('.footer__zones a')}
    liens_zones = ' '.join(f'<a href="{r}{noms[dedans(a)]}" lang="fr" hreflang="fr">{dedans(a)}</a>' for a in zones.select('a'))
    res = ''.join(f'<li><a href="{h}" target="_blank" rel="noopener" aria-label="{n}">{v}</a></li>' for h, n, v in RESEAUX)
    legal = dedans(s.select_one('.footer__legal > span'))
    return typo(f'''<footer class="mz-pied" aria-label="{m['pied']}">
  <div class="mz-pied__in">
    <div class="mz-pied__haut">
      <div><a class="mz-pied__logo" href="{r}{m['accueil']}"><img src="{r}images/logo-lm-horizontal-clair.svg" alt="{m['logo']}" width="128" height="48" loading="lazy"></a>
        <p class="mz-pied__signe">{dedans(s.select_one('.footer__sign'))}</p><p>{dedans(s.select_one('.footer__lede'))}</p>
        <p class="mz-pied__coord"><a href="tel:+33770883162">07 70 88 31 62</a><br><a href="mailto:lemansconciergerie@gmail.com">lemansconciergerie@gmail.com</a><br>72230 Mulsanne</p>
        <ul class="mz-pied__reseaux">{res}</ul></div>
      {cols}
    </div>
    <nav class="mz-pied__zones" aria-label="{zones['aria-label']}"><span>{dedans(zones.select_one('span'))}</span> {liens_zones}</nav>
    <div class="mz-pied__bas"><span>{legal}</span>{lien(credits)}</div>
  </div>
</footer>''', lang)


def rapide(lang):
    a, w = ('Appeler', 'Écrire sur WhatsApp au 07 70 88 31 62') if lang == 'fr' else ('Call', 'WhatsApp 07 70 88 31 62')
    nom = 'Contact rapide' if lang == 'fr' else 'Quick contact'
    return f'<nav class="mz-qc" aria-label="{nom}"><a href="tel:+33770883162" aria-label="{MOTS[lang]["tel"]}">{RAPIDE[0]}{a}</a><a href="https://wa.me/33770883162" target="_blank" rel="noopener" aria-label="{w}">{RAPIDE[1]}WhatsApp</a></nav>'


def photo_piece(n, r, tout=False, alt='', sizes='(max-aspect-ratio:3/2) 150vh, 100vw'):
    """Une photo de la visite : cadrage vertical sur téléphone, large ailleurs. « tout » : chargée tout de suite."""
    d = '' if tout else 'data-'
    tel = ', '.join(f'{r}images/visite/piece-{n}-tel-{w}.webp {w}w' for w in (600, 900)); large = ', '.join(f'{r}images/visite/piece-{n}-{w}.webp {w}w' for w in (1000, 1600, 2400))
    vide = 'src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" data-src' if not tout else 'src'
    return (f'<picture><source media="(max-aspect-ratio:4/5)" {d}srcset="{tel}" sizes="50vh"><img {vide}="{r}images/visite/piece-{n}-1600.webp" {d}srcset="{large}" sizes="{sizes}" alt="{alt}" width="1600" height="1067" decoding="async"'
            + (' fetchpriority="high"' if tout else '') + '></picture>')


def scene_fin(titre, texte, boutons, r):
    large = ', '.join(f'{r}images/visite/piece-0-{w}.webp {w}w' for w in (1000, 1600, 2400)); tel = ', '.join(f'{r}images/visite/piece-0-tel-{w}.webp {w}w' for w in (600, 900))
    b = ''.join(f'<a class="mz-btn{" mz-btn--plein" if i == 0 else ""}" href="{h}">{t}</a>' for i, (h, t) in enumerate(boutons))
    return f'''<section class="mz-fin" aria-labelledby="fin-h">
  <picture class="mz-fin__ph"><source media="(max-aspect-ratio:4/5)" srcset="{tel}" sizes="100vw"><img src="{r}images/visite/piece-0-1600.webp" srcset="{large}" sizes="100vw" alt="" width="1600" height="1067" loading="lazy" decoding="async"></picture>
  <h2 id="fin-h">{titre.replace('Rencontrons-nous', '<span style="white-space:nowrap">Rencontrons-nous</span>')}</h2><p>{texte}</p><div class="mz-btns">{b}</div>
</section>'''


# ---------------------------------------------------------------- <head>
def nettoie_tete(t):
    """Aperçu : rien pour les moteurs de recherche, aucune mesure d'audience."""
    if not APERCU: return t
    t = re.sub(r'<meta name="robots"[^>]*>', '', t); t = t.replace('<head>', '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
    for motif in (r'<link rel="canonical"[^>]*>', r'<link rel="alternate"[^>]*hreflang[^>]*>', r'<script type="application/ld\+json">.*?</script>', r'<script[^>]*data-website-id[^>]*></script>',
                  r'<script[^>]*src="[^"]*suivi\.js[^"]*"[^>]*></script>', r'<meta property="og:url"[^>]*>', r'<link rel="manifest"[^>]*>', r'<meta name="google-site-verification"[^>]*>'):
        t = re.sub(motif, '', t, flags=re.S)
    return t


def liens_locaux(t, r, lang):
    """Aperçu : les adresses complètes du site officiel deviennent des liens internes, pour rester dans l'aperçu."""
    if not APERCU: return t
    def f(m):
        chemin = m.group(2) or ''; ancre = m.group(3) or ''
        if chemin == '' or chemin.endswith('/'): chemin += 'index.html'
        return f'{m.group(1)}"{r}{chemin}{ancre}"' if (DOCS / chemin).exists() else m.group(0)
    t = re.sub(r'(href=)"https://lemansconciergerie\.fr/([^"#?]*)(#[^"]*)?"', f, t)
    # le formulaire reste utilisable, mais la demande est signalée comme un essai et la page de remerciement est celle de l'aperçu
    t = re.sub(r'(name="redirect" value=")https://lemansconciergerie\.fr/', lambda m: m.group(1) + ADRESSE, t)
    return t.replace('name="subject" value="', 'name="subject" value="[Aperçu du nouveau site] ')


def fichiers():
    """Copie seulement les images, polices, styles et scripts que les pages fabriquées utilisent."""
    def copie(source, cible):
        cible.parent.mkdir(parents=True, exist_ok=True)
        if source.resolve() != cible.resolve(): shutil.copy(source, cible)
    for d, cible, motif in ((P_VISITE, 'images/visite', '*.webp'), (P_FONTES, 'assets/fonts', '*')):
        for x in d.glob(motif): copie(x, SORTIE / cible / x.name)
    besoin = {'images/logo-lm-horizontal-clair.svg'}
    for p in SORTIE.rglob('*.html'):
        t = p.read_text(encoding='utf-8'); u = re.findall(r'\s(?:data-)?(?:src|href|poster)="([^"#?]+)', t)
        for ss in re.findall(r'\s(?:data-)?srcset="([^"]+)"', t): u += [x.split()[0] for x in ss.split(',') if x.strip()]
        for x in u:
            if re.match(r'[a-z]+:', x): continue
            besoin.add(os.path.relpath(p.parent / x, SORTIE).replace(os.sep, '/'))
    besoin |= {'assets/' + x.relative_to(DOCS / 'assets').as_posix() for d in ('kit', 'fonts') for x in (DOCS / 'assets' / d).rglob('*') if x.is_file()}
    n = manque = 0
    for b in sorted(besoin):
        cible = SORTIE / b
        if b.startswith('images/ouverture/'): source = P_OUVERTURE / Path(b).name
        else: source = DOCS / b
        if cible.exists() and not source.is_file(): continue
        if not source.is_file(): print('  manque', b); manque += 1; continue
        if cible.suffix == '.html': continue
        copie(source, cible); n += 1
    print('fichiers copiés', n, 'manquants', manque)


# ---------------------------------------------------------------- accueil
VISITE = {
    'fr': [('arrivee', 'Arrivée', None, None, None), ('accueil', 'Accueil', 'Arrivée autonome', 'Ils entrent quand ils veulent', 'Vos voyageurs récupèrent les clés dans la boîte à clés. Je réponds à leurs messages avant, pendant et après le séjour.'),
           ('salon', 'Salon', 'Votre annonce', 'Un logement qui donne envie de réserver', 'Création ou reprise de l’annonce comprise : photos, description et prix de départ. Vous gardez la main sur vos prix.'),
           ('sejour', 'Séjour', 'Ménage complet', 'Chaque pièce, toujours dans le même ordre', 'Cuisine, salle de bain, sols, poussière, poubelles, puis le réassort : papier toilette, savon, café, sel et poivre.'),
           ('chambre', 'Chambre', 'Linge compris', 'Des draps propres à chaque séjour', 'Je retire le linge utilisé, je refais les lits et je change les serviettes.'),
           ('bain', 'Bain', 'Contrôle final', '20 points vérifiés, puis les photos', 'Vous recevez une photo de chaque pièce avant chaque arrivée.'),
           ('exterieur', 'Extérieur', 'En option, sur devis', 'Piscine et pelouse aussi', 'Entretien de la piscine, tonte et remise des clés en main propre, selon vos besoins.')],
    'en': [('arrivee', 'Arrival', None, None, None), ('accueil', 'Entrance', 'Self check-in', 'They let themselves in, whenever suits them', 'Your guests collect the keys from the key box. I answer their messages before, during and after the stay.'),
           ('salon', 'Living room', 'Your listing', 'A home people want to book', 'Your listing set up or overhauled at no extra cost: photos, description and starting price. You stay in charge of your prices.'),
           ('sejour', 'Dining room', 'Full clean', 'Every room, always in the same order', 'Kitchen, bathroom, floors, dusting, bins, then restocking: toilet paper, soap, coffee, salt and pepper.'),
           ('chambre', 'Bedroom', 'Linen included', 'Clean sheets for every stay', 'I take away the used linen, make the beds and change the towels.'),
           ('bain', 'Bathroom', 'Final check', '20 points checked, then the photos', 'You get a photo of every room before each arrival.'),
           ('exterieur', 'Outside', 'Optional extras, on quote', 'The pool and the lawn too', 'Pool maintenance, mowing and handing over the keys in person, as you need them.')],
}
CADRES = ['62% 62%', '45% 55%', '50% 55%', '55% 55%', '50% 60%', '50% 50%', '50% 60%']
T = {
    'fr': dict(h1='Votre Airbnb au Mans, <em>prêt</em> entre chaque voyageur', entrer='Entrer dans la maison', passer='Passer la visite', pieces='Les pièces de la visite',
               prix_h='15 % des nuits louées, plus un forfait par séjour', prix_l='Une seule formule, des prix clairs, sans surprise.', prix_n='Forfait ménage et linge, à chaque séjour. ',
               calc_h='Calculez ce qu’il vous reste', type='Votre logement', nuit='Prix par nuit', nuits='Nuits louées par mois', sejours='Séjours par mois', qui='Qui paie le ménage ?', voy='Mes voyageurs', moi='Moi',
               reste='Il vous reste', loyers='Nuits louées', com='Commission de 15 %', voytxt='Ménage et linge, payés par vos voyageurs', moitxt='Ménage et linge',
               calc_n='Simulation à partir de vos chiffres, pas une promesse de revenus. Hors frais de plateforme, charges et impôts. Tout est calculé dans votre navigateur : rien n’est envoyé.',
               par_h='Un mois sans commission', par_p='Vous parlez de moi à un autre propriétaire. S’il me confie son logement, je vous offre ma commission pendant un mois sur le vôtre. Ménage et linge non compris.', par_l='Comment ça marche', par_u='tarifs.html#parrainage', tarifs_l='Voir tous les tarifs', tarifs_u='tarifs.html',
               vrai_s='Et en vrai ?', vrai_h='Une maison dont je m’occupe, à Mulsanne', vrai_p='Les photos de la visite sont des illustrations. Celles-ci montrent une vraie maison : quatre chambres, un jardin et huit couchages, dans un lotissement calme.', vrai_n='Photos publiées avec l’accord de l’hôte.', vrai_l='La conciergerie à Mulsanne',
               com_h='Quatre étapes pour commencer', zone_i='Conciergerie Airbnb à', faq_l='Toutes les questions', faq_u='faq.html'),
    'en': dict(h1='Your Airbnb in Le Mans, <em>ready</em> between every guest', entrer='Step inside', passer='Skip the tour', pieces='Rooms in the tour',
               prix_h='15% of the nights booked, plus a fee per stay', prix_l='One option, clear prices, no surprises.', prix_n='Cleaning and linen fee, for each stay. ',
               calc_h='Work out what you keep', type='Your property', nuit='Price per night', nuits='Nights booked per month', sejours='Stays per month', qui='Who pays for the cleaning?', voy='My guests', moi='I do',
               reste='You keep', loyers='Nights booked', com='15% commission', voytxt='Cleaning and linen, paid by your guests', moitxt='Cleaning and linen',
               calc_n='An estimate based on your own figures, not a promise of income. Platform fees, running costs and taxes not included. Everything is worked out in your browser: nothing is sent.',
               par_h='A month with no commission', par_p='You tell another owner about me. If they trust me with their property, I waive my commission on yours for a month. Cleaning and linen not included.', par_l='How it works', par_u='en/pricing.html#parrainage', tarifs_l='See all prices', tarifs_u='en/pricing.html',
               vrai_s='And in real life?', vrai_h='A house I look after, in Mulsanne', vrai_p='The photos in the tour are illustrations. These show a real house: four bedrooms, a garden and room for eight guests, on a quiet estate.', vrai_n='Photos published with the host’s permission.', vrai_l='',
               com_h='Four steps to get started', zone_i='Airbnb concierge in', faq_l='All questions', faq_u='en/faq.html'),
}
MAISON = {  # photos réelles de la maison de Mulsanne : (nom, légende fr, texte fr, légende en, texte en)
    'jardin': ('Le jardin et la terrasse', 'Maison de Mulsanne vue du jardin, avec sa terrasse et sa table d’extérieur', 'The garden and terrace', 'The Mulsanne house seen from the garden, with its terrace and outdoor table'),
    'sejour': ('Le séjour', 'Séjour avec une grande table en bois et des portes-fenêtres sur le jardin', 'The dining room', 'Dining room with a large wooden table and French windows onto the garden'),
    'cuisine': ('La cuisine', 'Cuisine blanche ouverte, avec un îlot et deux tabourets noirs', 'The kitchen', 'Open white kitchen with an island and two black stools'),
    'salon': ('Le salon', 'Salon de la maison de Mulsanne', 'The living room', 'Living room of the Mulsanne house'),
    'chambre': ('Une chambre', 'Chambre de la maison de Mulsanne', 'A bedroom', 'Bedroom in the Mulsanne house'),
    'chambre-etage': ('Une chambre à l’étage', 'Chambre à l’étage de la maison de Mulsanne', 'A bedroom upstairs', 'Upstairs bedroom in the Mulsanne house'),
}


def accueil(lang):
    f = 'index.html' if lang == 'fr' else 'en/index.html'; r = '' if lang == 'fr' else '../'; brut = lis(f); s = soupe(brut); t = T[lang]; m = MOTS[lang]
    # légendes et textes alternatifs des photos : ceux de la page Mulsanne
    if lang == 'fr':
        for fig in soupe(lis('conciergerie-mulsanne.html')).select('#maison figure.tile'):
            nom = re.search(r'maison-mulsanne-([a-z-]+)-1200', fig.img['src']).group(1); MAISON[nom] = (dedans(fig.figcaption), fig.img['alt'], *MAISON[nom][2:])
    k = 0 if lang == 'fr' else 2
    phs = '\n'.join(f'  <div class="mz-ph{" est-la" if n == 0 else ""}" style="--o:{o}">{photo_piece(n, r, n == 0)}</div>' for n, o in enumerate(CADRES))
    dots = ''.join(f'<a href="#{v[0]}"><span>{v[1]}</span></a>' for v in VISITE[lang])
    pieces = '\n'.join(f'''  <section class="mz-piece{" mz-piece--d" if i % 2 == 0 else ""}" id="{ident}" data-scene="{i}" aria-labelledby="{ident}-h"><div class="mz-verre mz-rv"><small class="mz-sur">{sur}</small><h2 id="{ident}-h">{h}</h2><p>{p}</p></div></section>'''
                       for i, (ident, _, sur, h, p) in enumerate(VISITE[lang]) if i)
    hero = s.select_one('.hero--film')
    # prix
    prix = ''.join(f'<div><dt>{dedans(li.select_one(".rows__name"))}</dt><dd>{dedans(li.select_one(".rows__value")).replace("sur devis", "Devis").replace("on quote", "Quote")}</dd></div>' for li in s.select('#tarifs .rows--spec li'))
    note_prix = dedans(s.select('#tarifs .t-small.muted')[1])
    fond = s.select_one('[data-offre-lancement]'); ft = dedans(fond.b); fp = re.sub(r'^\s*<b>.*?</b>\s*', '', dedans(fond)); fp = fp[0].upper() + fp[1:]
    def gliss(nom, label, mini, maxi, pas, val): return f'<div class="mz-gliss"><label for="c-{nom}">{label} <output for="c-{nom}" data-k="{nom}">{val}</output></label><input type="range" id="c-{nom}" name="{nom}" min="{mini}" max="{maxi}" step="{pas}" value="{val}"></div>'
    types = ''.join(f'<label><input type="radio" name="type" value="{v}"{" checked" if v == 70 else ""}><span>{n}</span></label>' for v, n in ((55, 'Studio'), (70, 'T2' if lang == 'fr' else '1 bedroom'), (90, 'T3' if lang == 'fr' else '2 bedrooms')))
    contrat = ''.join(f'<li class="mz-rv"><h3>{dedans(li.h4)}</h3><p>{dedans(li.p)}</p></li>' for li in s.select('.eng li'))
    pit = s.select_one('#pit-stop'); cmp_ = pit.select_one('.cmp'); im = cmp_.select('img')
    def image(i, extra=''): return f'<img src="{i["src"]}" alt="{html.escape(i["alt"])}" width="{i["width"]}" height="{i["height"]}" loading="lazy" decoding="async"' + (f' srcset="{i["srcset"]}" sizes="(max-width:860px) 94vw, 540px"' if i.get('srcset') else '') + f'{extra}>'
    mots = [dedans(x) for x in cmp_.select('.cmp__tag')]
    tl = ''.join(f'<li class="mz-rv"><time>{dedans(li.time)}</time><div><h3>{dedans(li.h3)}</h3><p>{dedans(li.p)}</p></div></li>' for li in pit.select('.tl__i'))
    murs = ''
    for i, nom in enumerate(['jardin', 'sejour', 'cuisine', 'salon', 'chambre', 'chambre-etage']):
        b = f'{r}images/maison-mulsanne-{nom}-1200'; taille = '(max-width:860px) 94vw, 740px' if i == 0 else '(max-width:860px) 47vw, 365px'
        murs += f'<figure class="mz-rv"><img src="{b}.webp" srcset="{b}.w400.webp 400w, {b}.w800.webp 800w, {b}.webp 1200w" sizes="{taille}" alt="{html.escape(MAISON[nom][k + 1])}" width="1200" height="900" loading="lazy" decoding="async"><figcaption>{MAISON[nom][k]}</figcaption></figure>'
    avis = s.select_one('#avis'); bloc_avis = ''
    if avis:
        cartes = ''.join(f'<figure class="mz-rv"><p class="mz-etoiles" role="img" aria-label="{c.select_one(".rv-card__stars")["aria-label"]}">★★★★★</p><blockquote>{dedans(c.blockquote)}</blockquote><figcaption><b>{dedans(c.figcaption.b)}</b>, {"avis laissé sur Airbnb" + (", traduit par Airbnb" if c.select_one(".rv-card__tr") else "")}</figcaption></figure>' for c in avis.select('.rv-card'))
        bloc_avis = f'<div class="mz-avis" id="avis"><div class="mz-rv"><h3>{dedans(avis.h2)}</h3><p class="mz-chapo">{dedans(avis.select_one(".t-lead"))}</p></div>{cartes}</div>'
    lien_vrai = f' <a class="mz-lien" href="{r}conciergerie-mulsanne.html">{t["vrai_l"]}{FLECHE}</a>' if t['vrai_l'] else ''
    com = s.select_one('#commencer')
    com_l = re.sub(r'^(Quatre étapes, |Four steps, with )', '', dedans(com.select_one('.t-lead'))); com_l = com_l[0].upper() + com_l[1:]  # le titre dit déjà « quatre étapes »
    etapes = ''.join(f'<li class="mz-rv"><small class="mz-sur">{li.select_one(".start__when").get_text(" ", strip=True)[2:]}</small><h3>{dedans(li.h3)}</h3><p>{dedans(li.select("p")[1])}</p></li>' for li in com.select('.start__i'))
    zone = s.select_one('#zone'); liens = zone.select('.zone-list a')
    def ville(a): return re.sub(r'^.*? (?:à|in) ', '', dedans(a), count=1)
    def loc(h): return r + re.sub(r'^(\.\./)+', '', h)
    communes = ''.join(f'<li><a href="{loc(a["href"])}"{" hreflang=fr" if lang == "en" else ""}>{ville(a)}{FLECHE}</a></li>' for a in liens if 'conciergerie-' in a['href'])
    plus = ''.join(f'<a class="mz-lien" href="{loc(a["href"])}"{" hreflang=fr" if lang == "en" else ""}>{dedans(a)}{FLECHE}</a>' for a in liens if 'conciergerie-' not in a['href'])
    faq = s.select_one('#faq'); questions = ''.join(f'<details><summary>{dedans(q.h3)}</summary><p>{dedans(q.p)}</p></details>' for q in faq.select('.faq__item'))
    con = s.select_one('#contact'); coord = ''.join(f'<div><dt>{dedans(li.select_one(".rows__name"))}</dt><dd>' + re.sub(r'\sclass="link"', '', dedans(li.select_one('.rows__value'))) + '</dd></div>' for li in con.select('.rows--spec li'))
    i0 = brut.index('<form class="form'); form = brut[i0:brut.index('</form>', i0) + 7]
    form = re.sub(r'<form class="form[^"]*"', '<form class="form mz-verre mz-rv"', form).replace('class="btn btn--primary"', 'class="mz-btn mz-btn--plein"').replace('class="link" ', '').replace(' class="link"', '')

    corps = f'''<div class="mz-prog" aria-hidden="true"></div>
<div class="mz-stage" aria-hidden="true">
{phs}
</div>
<nav class="mz-dots" aria-label="{t['pieces']}">{dots}</nav>
<a class="mz-passer est-cache" href="#tarifs">{t['passer']}{BAS}</a>
<main id="contenu">
  <section class="mz-arrivee" id="arrivee" data-scene="0" aria-labelledby="titre">
    <small class="mz-sur">{dedans(hero.select_one('.hero-notice'))}</small>
    <h1 id="titre" style="--n:1">{t['h1']}</h1>
    <p class="mz-arrivee__txt" style="--n:2">{dedans(hero.select_one('.hero__lead'))}</p>
    <div class="mz-btns" style="--n:3"><a class="mz-btn mz-btn--plein" href="#contact">{m['cta2']}</a><a class="mz-btn" href="#accueil">{t['entrer']}{BAS}</a></div>
  </section>
{pieces}

  <section class="mz-sec" id="tarifs" aria-labelledby="tarifs-h"><div class="mz-in">
    <div class="mz-tete mz-rv"><h2 id="tarifs-h">{t['prix_h']}</h2><p class="mz-chapo">{t['prix_l']}</p></div>
    <dl class="mz-prix mz-rv">{prix}</dl>
    <p class="mz-note">{t['prix_n']}{note_prix} <a class="mz-lien" href="{r}{t['tarifs_u']}">{t['tarifs_l']}</a></p>
    <form class="mz-calc" id="calcul" data-mz-calc data-voyageurs="{t['voytxt']}" data-moi="{t['moitxt']}">
      <h3>{t['calc_h']}</h3>
      <div>
        <fieldset><legend>{t['type']}</legend><div class="mz-seg">{types}</div></fieldset>
        {gliss('prix', t['nuit'], 30, 250, 5, 70)}{gliss('nuits', t['nuits'], 0, 30, 1, 15)}{gliss('sejours', t['sejours'], 0, 15, 1, 5)}
        <fieldset style="margin:18px 0 0"><legend>{t['qui']}</legend><div class="mz-seg"><label><input type="radio" name="menage" value="voyageurs" checked><span>{t['voy']}</span></label><label><input type="radio" name="menage" value="moi"><span>{t['moi']}</span></label></div></fieldset>
      </div>
      <div class="mz-calc__res" aria-live="polite">{t['reste']}<strong class="mz-total" data-k="reste">{"892 €" if lang == "fr" else "€892"}</strong>
        <dl class="mz-compte"><div><dt>{t['loyers']}</dt><dd data-k="loyers">{"1 050 €" if lang == "fr" else "€1,050"}</dd></div><div><dt>{t['com']}</dt><dd data-k="com">{"− 158 €" if lang == "fr" else "− €158"}</dd></div><div><dt data-k="mentexte">{t['voytxt']}</dt><dd data-k="men">{"350 €" if lang == "fr" else "€350"}</dd></div></dl>
        <p class="mz-note">{t['calc_n']}</p></div>
    </form>
    <div class="mz-offres"><div class="mz-offre mz-rv" data-offre-lancement><h3>{ft}</h3><p>{fp}</p></div><div class="mz-offre mz-rv"><h3>{t['par_h']}</h3><p>{t['par_p']}</p><a class="mz-lien" href="{r}{t['par_u']}">{t['par_l']}{FLECHE}</a></div></div>
  </div></section>

  <section class="mz-sec mz-sec--clair" id="engagements" aria-labelledby="eng-h"><div class="mz-in">
    <div class="mz-tete mz-rv"><h2 id="eng-h">{dedans(s.select_one('#gar-h'))}</h2></div>
    <ul class="mz-cols mz-cols--3">{contrat}</ul>
  </div></section>

  <section class="mz-sec" id="pit-stop" aria-labelledby="pit-h"><div class="mz-in">
    <div class="mz-tete mz-tete--2 mz-rv"><h2 id="pit-h">{dedans(pit.h2)}</h2><p class="mz-chapo">{dedans(pit.select_one('.t-lead'))}</p></div>
    <div class="mz-duo">
      <figure class="mz-cmp mz-rv"><div class="mz-cmp__cadre">{image(im[0])}<div class="mz-cmp__avant">{image(im[1])}</div><span class="mz-cmp__mot">{mots[0]}</span><span class="mz-cmp__mot mz-cmp__mot--d">{mots[1]}</span><span class="mz-cmp__trait" aria-hidden="true"><i>{COTES}</i></span><input type="range" min="0" max="100" value="50" aria-label="{cmp_.select_one('input')['aria-label']}"></div><figcaption>{dedans(pit.figcaption)}</figcaption></figure>
      <div><ol class="mz-tl">{tl}</ol><p class="mz-note">{dedans(pit.select_one('.tl__note'))}</p></div>
    </div>
  </div></section>

  <section class="mz-sec mz-sec--clair" id="maison" aria-labelledby="maison-h"><div class="mz-in">
    <div class="mz-tete mz-rv"><small class="mz-sur">{t['vrai_s']}</small><h2 id="maison-h">{t['vrai_h']}</h2><p class="mz-chapo">{t['vrai_p']}</p></div>
    <div class="mz-murs">{murs}</div>
    <p class="mz-note">{t['vrai_n']}{lien_vrai}</p>
    {bloc_avis}
  </div></section>

  <section class="mz-sec" id="commencer" aria-labelledby="com-h"><div class="mz-in">
    <div class="mz-tete mz-tete--2 mz-rv"><h2 id="com-h">{t['com_h']}</h2><p class="mz-chapo">{com_l}</p></div>
    <ol class="mz-cols mz-cols--4">{etapes}</ol>
  </div></section>

  <section class="mz-sec mz-sec--clair" id="zone" aria-labelledby="zone-h"><div class="mz-in mz-lieux">
    <div class="mz-rv"><h2 id="zone-h">{dedans(zone.h2)}</h2><p class="mz-chapo">{dedans(zone.select_one('.t-lead'))}</p></div>
    <div class="mz-rv"><small class="mz-sur">{t['zone_i']}</small><ul>{communes}</ul><div class="mz-lieux__plus">{plus}</div></div>
  </div></section>

  <section class="mz-sec" id="faq" aria-labelledby="faq-h"><div class="mz-in">
    <div class="mz-tete mz-rv"><h2 id="faq-h">{dedans(faq.h2)}</h2></div>
    <div class="mz-questions">{questions}</div>
    <p><a class="mz-lien" href="{r}{t['faq_u']}">{t['faq_l']}{FLECHE}</a></p>
  </div></section>

  <section class="mz-contact" id="contact" aria-labelledby="contact-h">
    <div class="mz-contact__voile" aria-hidden="true"></div>
    <div class="mz-rv"><h2 id="contact-h">{dedans(con.h2).replace('Rencontrons-nous', '<span style="white-space:nowrap">Rencontrons-nous</span>')}</h2><p class="mz-contact__txt">{dedans(con.select_one('.t-lead'))}</p><dl class="mz-coord">{coord}</dl></div>
    {form}
  </section>
</main>'''
    tete = brut[:brut.index('</head>')]
    for motif in (r'<link rel="preload" as="image"[^>]*>\n?', r'<link rel="preload"[^>]*as="font"[^>]*>\n?', r'<link rel="stylesheet" href="[^"]*site-kit[^"]*">\n?', r'<style>.*?</style>\n?', r"<script>document\.documentElement.*?</script>\n?", r'<link rel="modulepreload"[^>]*>', r'<!-- type: service.*?-->\n?'):
        tete = re.sub(motif, '', tete, flags=re.S)
    tete = re.sub(r'<html[^>]*>', f'<html lang="{lang}">', tete); tete = re.sub(r'<meta name="theme-color"[^>]*>', '<meta name="theme-color" content="#0b111d">\n<meta name="color-scheme" content="dark">', tete)
    tete = nettoie_tete(tete) + f'''<link rel="preload" href="{r}assets/fonts/newsreader-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/maison.css?v={VERSION}">
<script>document.documentElement.classList.add('mz-js')</script>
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
{fin}</body>
</html>
'''
    return f, liens_locaux(page, r, lang)


if __name__ == '__main__':
    exec((ICI / 'interieur.py').read_text(encoding='utf-8')) if (ICI / 'interieur.py').exists() else None
    (SORTIE / 'assets/fonts').mkdir(parents=True, exist_ok=True)
    for l in ('fr', 'en'):
        f, p = accueil(l); (SORTIE / f).parent.mkdir(parents=True, exist_ok=True); (SORTIE / f).write_text(p, encoding='utf-8'); print(f, len(p))
    toutes()
    (SORTIE / 'assets/maison.css').write_text((ICI / 'maison.css').read_text(encoding='utf-8') + (ICI / 'interieur.css').read_text(encoding='utf-8'), encoding='utf-8'); shutil.copy(ICI / 'maison.js', SORTIE / 'assets/maison.js')
    fichiers()
