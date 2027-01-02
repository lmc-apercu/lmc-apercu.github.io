#!/usr/bin/env python3
"""Site animé « la chambre se prépare toute seule » : fabrique le site complet à partir des pages officielles.

    python3 construit.py <docs du site officiel> <dossier de sortie> [--officiel] [--court]

Les textes, les prix, les avis et le formulaire viennent des pages officielles : ils ne sont écrits qu'à un seul endroit.
Sans --officiel, on fabrique un aperçu : pages non indexées, sans mesure d'audience, liens qui restent dans l'aperçu.
Avec --court, l'accueil commence par un film qui se joue tout seul, suivi des sept étapes sur un écran (court.css, court.js) ; sans, le film avance avec le défilement."""
import html, os, re, shutil, sys
from pathlib import Path
from urllib.parse import urljoin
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
VERSION = '13'
MARQUE_JS = "<script>(c=>{c.add('mz-js');if(!matchMedia('(prefers-reduced-motion: reduce)').matches){c.add('mz-anime');setTimeout(()=>window.MZ||c.remove('mz-anime'),5000)}})(document.documentElement.classList)</script>"  # si le script d'animation n'arrive pas, tout redevient visible
if not APERCU:  # le bandeau des cookies va s'ouvrir : sa place est réservée dès le début, pour que le texte ne bouge pas ; rendue si le bandeau n'arrive pas
    MARQUE_JS = MARQUE_JS.replace('})(document', ";let k=0;try{k=JSON.parse(localStorage.getItem('lmc-cookies')).date}catch(e){}if(Date.now()-k>=15724800000){c.add('a-bandeau');addEventListener('load',()=>document.querySelector('.cookies')||c.remove('a-bandeau'))}})(document", 1)

FLECHE = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 10h13M11.5 5l5 5-5 5"/></svg>'
BAS = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3.5v13M5 11.5l5 5 5-5"/></svg>'
COTES = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/></svg>'

NAV = {
    'fr': [('services.html', 'Services'), ('qui-suis-je.html', 'Qui suis-je'), ('tarifs.html', 'Tarifs'), ('faq.html', 'Questions'), ('que-faire-au-mans.html', 'Le Mans'), ('blog.html', 'Blog')],
    'en': [('en/services.html', 'Services'), ('en/about.html', 'About'), ('en/pricing.html', 'Pricing'), ('en/faq.html', 'Questions'), ('en/things-to-do-in-le-mans.html', 'Le Mans'), ('en/blog.html', 'Blog')],
}
MOTS = {
    'fr': dict(saut='Aller au contenu', nav='Menu principal', logo='Le Mans Conciergerie, accueil', ouvre='Ouvrir le menu', ferme='Fermer le menu', cta='Audit gratuit', cta2='Demander mon audit gratuit',
               accueil='index.html', autre='EN', autrelang='en', autrenom='English version', tel='Appeler le 07 70 88 31 62', pied='Pied de page', meubles='Images 3D d’illustration, meubles : Amazon.com (<a href="https://creativecommons.org/licenses/by/4.0/deed.fr" rel="license noopener" target="_blank">CC BY 4.0</a>, adaptés).'),
    'en': dict(saut='Skip to content', nav='Main menu', logo='Le Mans Conciergerie, home', ouvre='Open the menu', ferme='Close the menu', cta='Free audit', cta2='Request my free audit',
               accueil='en/index.html', autre='FR', autrelang='fr', autrenom='Version française', tel='Call 07 70 88 31 62', pied='Footer', meubles='3D illustration images, furniture: Amazon.com (<a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener" target="_blank">CC BY 4.0</a>, adapted).'),
}


CORRECTIONS = [  # ce qui a changé sur le site depuis les anciennes pages de départ
    (r'lemansconciergerie@gmail\.com', 'lemansconciergerie@outlook.fr'),
    (r'Roman, entrepreneur au([ \xa0]|&nbsp;)Mans', r'Roman, votre conciergerie au\1Mans'),
    (r'Je m’appelle Roman, je suis entrepreneur au([ \xa0]|&nbsp;)Mans et je fais', 'Je m’appelle Roman et je fais'),
    (r'run by Roman, an entrepreneur in Le Mans:', 'run by Roman, all year round in Le Mans:'),
    (r'My name is Roman, and I’m an entrepreneur in Le Mans\. I run', 'My name is Roman, and I run'),
    (r'Roman, an entrepreneur in Le Mans', 'Roman, your concierge in Le Mans'),
    (r'Je ne vous demande pas de me croire sur parole\. ', ''),
    (r'Because you don[\'’]t have to take my word for it: you see', 'You see'),
    (r' Si vous cherchez une agence qui loue en votre nom et encaisse les loyers, ce n[\'’]est pas mon métier\.', ''),
]


def lis(f):
    t = (DOCS / f).read_text(encoding='utf-8')
    for a, b in CORRECTIONS: t = re.sub(a, b, t)
    return t
def soupe(t): return BeautifulSoup(t, 'lxml')
def dedans(e): return e.decode_contents().strip() if e else ''


def typo(t, lang):
    """Espaces insécables avant : ; ? ! € % en français, hors des balises."""
    if lang != 'fr': return re.sub(r'<!--.*?-->|<[^>]*>|[^<]+', lambda m: m.group(0) if m.group(0).startswith('<') else re.sub(r'(?<=\b24) (?=Hours\b)', '\u00a0', re.sub(r"(?<=\w)'(?=\w|\s|$)", '’', m.group(0))), t, flags=re.S)
    def morceau(m):
        s = m.group(0)
        if s.startswith('<'): return s
        s = re.sub(r"(?<=\w)'(?=\w)", '’', s)
        s = re.sub(r'\b([Ll]e|[Aa]u|[Dd]u) (?=Mans\b)', '\\1\u00a0', s)
        s = re.sub(r'(?<=\d) (?=(?:h|min|km|mois|points|jours|ménages|premiers|étapes|Heures|Hours|T\d)\b)', '\u00a0', s)
        return re.sub(r'[ \u202f](?=[:;?!€%»])', '\u00a0', re.sub(r'(?<=«) ', '\u00a0', s))
    return re.sub(r'<!--.*?-->|<[^>]*>|[^<]+', morceau, t, flags=re.S)


# ---------------------------------------------------------------- éléments communs
def reseaux_svg():
    """Les liens tels que « outils/reseaux.py » les écrit : cet outil continue de marcher sur les nouvelles pages."""
    return re.search(r'<!-- RESEAUX --><ul class="reseaux">(.*?)</ul><!-- /RESEAUX -->', lis('index.html'), flags=re.S).group(1)
def rapide_svg():
    s = soupe(lis('index.html')); return [str(x.find('svg')) for x in s.select('nav.qc a')]
RESEAUX, RAPIDE = reseaux_svg(), rapide_svg()


def entete(fichier, lang, r, autre):
    m = MOTS[lang]
    liens = ''.join(f'<a href="{r}{h}" style="--i:{i}"' + (' aria-current="page"' if h == fichier else '') + f'>{n}</a>' for i, (h, n) in enumerate(NAV[lang]))
    return f'''<a class="mz-saut" href="#contenu">{m['saut']}</a>
<header class="mz-nav">
  <a class="mz-logo" href="{r}{m['accueil']}"><img src="{r}images/logo-lm-horizontal-clair.svg" alt="{m['logo']}" width="128" height="48"></a>
  <nav class="mz-menu" id="mz-menu" aria-label="{m['nav']}">{liens}<a class="mz-menu__lang" href="{autre}" lang="{m['autrelang']}" hreflang="{m['autrelang']}" aria-label="{m['autre']}, {m['autrenom']}" style="--i:6">{m['autre']}</a><a class="mz-menu__cta" href="{r}{m['accueil']}#contact" style="--i:7">{m['cta2']}</a><a class="mz-menu__tel" href="tel:+33770883162" style="--i:8">07 70 88 31 62</a></nav>
  <a class="mz-btn mz-nav__cta" href="{r}{m['accueil']}#contact">{m['cta']}</a>
  <button class="mz-burger" type="button" aria-expanded="false" aria-controls="mz-menu" aria-label="{m['ouvre']}" data-ouvre="{m['ouvre']}" data-ferme="{m['ferme']}"><i></i><i></i></button>
</header>'''


def pied(lang, r):
    """Le pied de page officiel, avec les mêmes liens, dans la nouvelle présentation."""
    s = soupe(lis('index.html' if lang == 'fr' else 'en/index.html')).select_one('footer'); m = MOTS[lang]
    def lien(a):
        h = a['href']; h = h if re.match(r'https?:|mailto:|tel:', h) else r + re.sub(r'^(\.\./)+', '', h); return f'<a href="{h}">{dedans(a)}</a>'
    cols = ''.join(f'<div class="mz-pied__col"><p class="mz-pied__t">{dedans(c.select_one(".footer__h"))}</p><ul>' + ''.join(f'<li>{lien(a)}</li>' for a in c.select('a')) + '</ul></div>' for c in s.select('.footer__col'))
    cols = re.sub(r'(<li><a href="[^"]*(?:tarifs|pricing)\.html">[^<]*</a></li>)(<li><a href="[^"]*(?:qui-suis-je|about)\.html">[^<]*</a></li>)', r'\2\1', cols)  # même ordre que le menu
    zones = s.select_one('.footer__zones'); credits = s.select_one('.credits')
    # en anglais, les communes mènent aux vraies pages (en français) au lieu de l'accueil
    noms = {dedans(a): a['href'] for a in soupe(lis('index.html')).select('.footer__zones a')}
    liens_zones = ' '.join(f'<a href="{r}{noms[dedans(a)]}" lang="fr" hreflang="fr">{dedans(a)}</a>' for a in zones.select('a'))
    legal = dedans(s.select_one('.footer__legal > span'))
    n = iter(range(99)); nom = ''.join('<span>' + ''.join(f'<i style="--i:{next(n)}">{x}</i>' for x in mot.replace(' ', '\u00a0')) + '</span>' for mot in ('Le Mans', 'Conciergerie'))
    return typo(f'''<footer class="mz-pied" aria-label="{m['pied']}">
  <div class="mz-pied__in">
    <div class="mz-pied__haut">
      <div><a class="mz-pied__logo" href="{r}{m['accueil']}"><img src="{r}images/logo-lm-horizontal-clair.svg" alt="{m['logo']}" width="128" height="48" loading="lazy"></a>
        <p class="mz-pied__signe">{dedans(s.select_one('.footer__sign'))}</p><p>{dedans(s.select_one('.footer__lede'))}</p>
        <p class="mz-pied__coord"><a href="tel:+33770883162">07 70 88 31 62</a><br><a href="mailto:lemansconciergerie@outlook.fr">lemansconciergerie@outlook.fr</a><br>72230 Mulsanne</p>
        <!-- RESEAUX --><ul class="mz-pied__reseaux">{RESEAUX}</ul><!-- /RESEAUX --></div>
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
            besoin.add(x[1:] if x.startswith('/') else os.path.relpath(p.parent / x, SORTIE).replace(os.sep, '/'))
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


def officiel():
    """Ce que le site officiel a en plus de l'aperçu : suivi du calcul de l'accueil, dates du plan du site, couleurs de l'application."""
    from datetime import date
    def change(nom, *paires):
        t = (DOCS / nom).read_text(encoding='utf-8')
        for a, b in paires: assert re.search(a, t), (nom, a); t = re.sub(a, b, t)
        (SORTIE / nom).write_text(t, encoding='utf-8')
    # le bandeau : plus petit sur téléphone ; tant qu'il est ouvert à l'arrivée, la classe « a-bandeau » décale ce qu'il cacherait
    petit = """@media(max-width:700px){.cookies{left:8px;bottom:calc(8px + env(safe-area-inset-bottom));width:calc(100vw - 16px);padding:14px 16px 12px;font-size:14px;line-height:1.4}
.cookies a{white-space:nowrap}.cookies p,.cookies label{margin-bottom:10px}.cookies .cookies__t{margin-bottom:2px}.cookies__b button{padding:8px 6px}}
@media(min-width:351px) and (max-width:700px){.cookies:not(.cookies--d){display:grid;grid-template-columns:1fr auto;align-items:center}.cookies:not(.cookies--d) p{grid-column:1/-1}.cookies:not(.cookies--d) .cookies__c{width:auto;margin:0 0 0 12px;padding:0 4px}}
@media(prefers-reduced-motion:no-preference){.cookies{animation:cookies .5s cubic-bezier(.2,.8,.2,1) both}@keyframes cookies{from{opacity:0;transform:translateY(18px)}}}"""
    change('assets/suivi.js',
           (r"querySelectorAll\('\[data-calc\]'\)", "querySelectorAll('[data-calc], [data-mz-calc]')"),
           (r"@media\(min-width:900px\)\{\.cookies\{left:auto;right:16px\}\}", lambda m: m[0] + '\n' + petit),
           (r"'Learn more'", "'About cookies'"),
           (r"  let boite = null;\n", "  let boite = null; const place = document.documentElement.classList;\n"),
           (r"function fermer\(\) \{ if \(boite\) boite\.remove\(\); boite = null; \}", "function fermer() { if (boite) boite.remove(); boite = null; place.remove('a-bandeau'); }"),
           (r"    fermer\(\);\n    boite = document\.createElement\('div'\);\n    boite\.className = 'cookies';", "    const reserve = !focus || place.contains('a-bandeau'); // le texte de la page se place au-dessus du bandeau\n    fermer();\n    boite = document.createElement('div');\n    boite.className = 'cookies' + (detail ? ' cookies--d' : '');"),
           (r"    document\.body\.append\(boite\);\n", "    document.body.append(boite); place.toggle('a-bandeau', reserve);\n"))
    change('sitemap.xml', (r'<lastmod>[^<]*</lastmod>', f'<lastmod>{date.today().isoformat()}</lastmod>'))
    change('site.webmanifest', (r'"(background_color|theme_color)": "[^"]*"', r'"\1": "#0b111d"'))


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
    if not APERCU: officiel()
