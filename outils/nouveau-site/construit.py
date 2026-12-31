#!/usr/bin/env python3
"""Site animé « la chambre se prépare toute seule » : fabrique le site complet à partir des pages officielles.

    python3 construit.py <docs du site officiel> <dossier de sortie> [--officiel] [--court]

Les textes, les prix, les avis et le formulaire viennent des pages officielles : ils ne sont écrits qu'à un seul endroit.
Sans --officiel, on fabrique un aperçu : pages non indexées, sans mesure d'audience, liens qui restent dans l'aperçu.
Avec --court, l'accueil commence par un film qui se joue tout seul, suivi des sept étapes sur un écran (court.css, court.js) ; sans, le film avance avec le défilement."""
import html, os, re, shutil, sys
from pathlib import Path
from bs4 import BeautifulSoup

ICI = Path(__file__).resolve().parent
DOCS, SORTIE = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
APERCU, COURT = '--officiel' not in sys.argv, '--court' in sys.argv
NOM = 'nouveau-site-court' if COURT else 'nouveau-site'
ADRESSE = f'https://lmc-apercu.github.io/{NOM}/'  # où l'aperçu est publié
SITE = 'https://lemansconciergerie.fr/'
TRAVAIL, DEJA = ICI.parent / 'sortie', ICI.parent.parent / NOM  # photos et police préparées : dossier de travail, sinon l'aperçu déjà publié
P_OUVERTURE, P_FONTES = (TRAVAIL / 'hero', TRAVAIL / 'fonts') if TRAVAIL.exists() else (DEJA / 'images/ouverture', DEJA / 'assets/fonts')
P_FILM = ICI.parent.parent / 'film/web' if (ICI.parent.parent / 'film/web').exists() else DEJA / 'images/film'  # film, images fixes et gros plans calculés en 3D
P_COURT = ICI.parent / 'court/web' if (ICI.parent / 'court/web').exists() else DEJA / 'images/film'  # le film court, en vidéo
P_PHOTOS = ICI / 'photos' if (ICI / 'photos').exists() else DEJA / 'images'  # les photos de la maison de Mulsanne
VERSION = '12'
MARQUE_JS = "<script>(c=>{c.add('mz-js');if(!matchMedia('(prefers-reduced-motion: reduce)').matches){c.add('mz-anime');setTimeout(()=>window.MZ||c.remove('mz-anime'),5000)}})(document.documentElement.classList)</script>"  # si le script d'animation n'arrive pas, tout redevient visible

FLECHE = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 10h13M11.5 5l5 5-5 5"/></svg>'
BAS = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3.5v13M5 11.5l5 5 5-5"/></svg>'
COTES = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/></svg>'

NAV = {
    'fr': [('tarifs.html', 'Tarifs'), ('services.html', 'Services'), ('qui-suis-je.html', 'Qui suis-je'), ('faq.html', 'Questions'), ('que-faire-au-mans.html', 'Le Mans'), ('blog.html', 'Blog')],
    'en': [('en/pricing.html', 'Pricing'), ('en/services.html', 'Services'), ('en/about.html', 'About'), ('en/faq.html', 'Questions'), ('en/things-to-do-in-le-mans.html', 'Le Mans'), ('en/blog.html', 'Blog')],
}
MOTS = {
    'fr': dict(saut='Aller au contenu', nav='Menu principal', logo='Le Mans Conciergerie, accueil', ouvre='Ouvrir le menu', ferme='Fermer le menu', cta='Audit gratuit', cta2='Demander mon audit gratuit',
               accueil='index.html', autre='EN', autrelang='en', autrenom='English version', tel='Appeler le 07 70 88 31 62', pied='Pied de page', meubles='Images 3D d’illustration, meubles : Amazon.com (<a href="https://creativecommons.org/licenses/by/4.0/deed.fr" rel="license noopener" target="_blank">CC BY 4.0</a>, adaptés).'),
    'en': dict(saut='Skip to content', nav='Main menu', logo='Le Mans Conciergerie, home', ouvre='Open the menu', ferme='Close the menu', cta='Free audit', cta2='Request my free audit',
               accueil='en/index.html', autre='FR', autrelang='fr', autrenom='Version française', tel='Call 07 70 88 31 62', pied='Footer', meubles='3D illustration images, furniture: Amazon.com (<a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener" target="_blank">CC BY 4.0</a>, adapted).'),
}


def lis(f): return (DOCS / f).read_text(encoding='utf-8')
def soupe(t): return BeautifulSoup(t, 'lxml')
def dedans(e): return e.decode_contents().strip() if e else ''


def typo(t, lang):
    """Espaces insécables avant : ; ? ! € % en français, hors des balises."""
    if lang != 'fr': return re.sub(r'<[^>]*>|[^<]+', lambda m: m.group(0) if m.group(0).startswith('<') else re.sub(r'(?<=\b24) (?=Hours\b)', '\u00a0', re.sub(r"(?<=\w)'(?=\w|\s|$)", '’', m.group(0))), t)
    def morceau(m):
        s = m.group(0)
        if s.startswith('<'): return s
        s = re.sub(r"(?<=\w)'(?=\w)", '’', s)
        s = re.sub(r'\b([Ll]e|[Aa]u|[Dd]u) (?=Mans\b)', '\\1\u00a0', s)
        s = re.sub(r'(?<=\d) (?=(?:h|min|km|mois|points|jours|ménages|premiers|étapes|Heures|Hours|T\d)\b)', '\u00a0', s)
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
    n = iter(range(99)); nom = ''.join('<span>' + ''.join(f'<i style="--i:{next(n)}">{x}</i>' for x in mot.replace(' ', '\u00a0')) + '</span>' for mot in ('Le Mans', 'Conciergerie'))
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
    <div class="mz-pied__bas"><span>{legal}</span><span>{m['meubles']}</span>{lien(credits)}</div>
  </div>
  <div class="mz-pied__nom" aria-hidden="true">{nom}</div>
</footer>''', lang)


def rapide(lang):
    a, w = ('Appeler', 'Écrire sur WhatsApp au 07 70 88 31 62') if lang == 'fr' else ('Call', 'WhatsApp 07 70 88 31 62')
    nom = 'Contact rapide' if lang == 'fr' else 'Quick contact'
    return f'<nav class="mz-qc" aria-label="{nom}"><a href="tel:+33770883162" aria-label="{MOTS[lang]["tel"]}">{RAPIDE[0]}{a}</a><a href="https://wa.me/33770883162" target="_blank" rel="noopener" aria-label="{w}">{RAPIDE[1]}WhatsApp</a></nav>'


def scene_fin(titre, texte, boutons, r):
    b = ''.join(f'<a class="mz-btn{" mz-btn--plein" if i == 0 else ""}" href="{h}">{t}</a>' for i, (h, t) in enumerate(boutons))
    return f'''<section class="mz-fin" aria-labelledby="fin-h">
  <div class="mz-fin__ph" aria-hidden="true">{film_img('1770', r, extra=' loading="lazy"')}<div class="mz-fin__on">{film_img('2070', r, extra=' loading="lazy"')}</div></div>
  <h2 id="fin-h" data-mots>{titre}</h2><p class="mz-rv">{texte}</p><div class="mz-btns mz-rv" style="--d:.1s">{b}</div>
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
    for d, cible, motif in ((P_FONTES, 'assets/fonts', '*'), (P_FILM, 'images/film', '*')):
        for x in d.glob(motif):
            if not x.name.startswith(('gros-reassort', 'film-') if COURT else 'gros-reassort'): copie(x, SORTIE / cible / x.name)  # ce gros plan ne sert nulle part ; le début court n'a pas besoin des images du film une par une
    if COURT:
        for x in P_COURT.glob('film-court*'): copie(x, SORTIE / 'images/film' / x.name)
    besoin = {'images/logo-lm-horizontal-clair.svg'}
    for p in SORTIE.rglob('*.html'):
        t = p.read_text(encoding='utf-8'); u = re.findall(r'\s(?:data-)?(?:src|href|poster)="([^"#?]+)', t)
        for ss in re.findall(r'\s(?:data-)?srcset="([^"]+)"', t): u += [x.split()[0] for x in ss.split(',') if x.strip()]
        for x in u:
            if re.match(r'[a-z]+:', x): continue
            besoin.add(os.path.relpath(p.parent / x, SORTIE).replace(os.sep, '/'))
    besoin |= {'assets/' + x.relative_to(DOCS / 'assets').as_posix() for d in ('fonts',) for x in (DOCS / 'assets' / d).rglob('*') if x.is_file()}
    n = manque = 0
    for b in sorted(besoin):
        cible = SORTIE / b
        if b.startswith('images/ouverture/'): source = P_OUVERTURE / Path(b).name
        elif b.startswith('images/maison-mulsanne-'): source = P_PHOTOS / Path(b).name
        else: source = DOCS / b
        if cible.exists() and not source.is_file(): continue
        if not source.is_file(): print('  manque', b); manque += 1; continue
        if cible.suffix == '.html': continue
        copie(source, cible); n += 1
    print('fichiers copiés', n, 'manquants', manque)


if __name__ == '__main__':
    for x in ('accueil.py', 'interieur.py'): exec(compile((ICI / x).read_text(encoding='utf-8'), str(ICI / x), 'exec'))
    (SORTIE / 'assets/fonts').mkdir(parents=True, exist_ok=True)
    for l in ('fr', 'en'):
        f, p = accueil(l); (SORTIE / f).parent.mkdir(parents=True, exist_ok=True); (SORTIE / f).write_text(p, encoding='utf-8'); print(f, len(p))
    toutes()
    for x in ('maison.css', 'maison.js', 'accueil.css', 'interieur.css', 'interieur.js'): shutil.copy(ICI / x, SORTIE / 'assets' / x)
    (SORTIE / 'assets/accueil.js').write_text(''.join((ICI / f'accueil.{x}.js').read_text(encoding='utf-8') for x in ('tete', 'calc', 'fin')), encoding='utf-8')
    if COURT:  # le début court remplace le film long, dans le style et dans le script
        for x, a, b in (('accueil.css', '/* ---------- le film ---------- */', '/* ---------- bande de mots ---------- */'), ('accueil.js', '  /* ---------- le film : la même chambre', '  /* ---------- bande de mots')):
            t = (SORTIE / 'assets' / x).read_text(encoding='utf-8'); (SORTIE / 'assets' / x).write_text(t[:t.index(a)] + (ICI / x.replace('accueil', 'court')).read_text(encoding='utf-8') + t[t.index(b):], encoding='utf-8')
    fichiers()
