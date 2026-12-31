# pages intérieures : même texte, même structure, nouvel habillage. Fichier lu par construit.py.
PALETTE = ''':root {
  --p-bg: #0b111d; --p-surface: #101828; --p-ink: #f7f6f2; --p-muted: #b9bfcc;
  --p-accent: #e3c278; --p-accent-ink: #0b111d; --p-action: #d0a84e; --p-action-ink: #0b111d;
  --p-inv-bg: #0b111d; --p-inv-surface: #101828; --p-inv-ink: #f7f6f2; --p-inv-muted: #b9bfcc;
  --p-inv-accent: #e3c278; --p-inv-accent-ink: #0b111d; --p-inv-action: #d0a84e; --p-inv-action-ink: #0b111d;
  --font-display: "Newsreader Maison", Georgia, serif;
  --font-text: "Hanken Grotesk", system-ui, sans-serif;
  --display-weight: 300;
  --display-tracking: -0.02em;
  --display-tracking-xl: -0.02em;
  --ly-scale: 1.06;
}'''
GRANDES = {p.name.rsplit('-', 1)[0] for p in P_OUVERTURE.glob('*-1600.webp')}
RATIO = {}
EXCLUES = {'audit.html', 'conciergerie-airbnb.html', 'en/airbnb-booking-management.html', 'en/audit.html', 'moi.html', '404.html', 'en/404.html'}


def grande_photo(src):
    """La photo d'ouverture en grand quand on l'a : renvoie (balise img, pleine largeur ?)."""
    m = re.search(r'images/(\d{10,}-[0-9a-f]+)-\d+\.webp', src); return m.group(1) if m and m.group(1) in GRANDES else None


def credit(src, lang):
    """Auteur et licence d'une photo de Wikimedia Commons, repris de la page « Que faire au Mans »."""
    if 'activites/' not in src: return ''
    nom = re.sub(r'-hd$', '', Path(src).stem)
    for im in soupe(lis('que-faire-au-mans.html')).select('figure img'):
        if Path(im['src']).stem == nom:
            c = im.find_parent('figure').find('figcaption'); t = dedans(c).strip()
            return '<p class="mz-ouvre__credit">' + (t if lang == 'fr' else re.sub(r'^Photo\s*:\s*', 'Photo: ', t)) + '</p>'
    raise SystemExit('crédit introuvable : ' + src)


def ouverture(copie, img, r, ident='hero-h', lang='fr'):
    """Ouverture d'une page : photo en pleine largeur si elle est assez grande, sinon dans un cadre à sa bonne taille."""
    g = grande_photo(img['src']); alt = html.escape(img.get('alt', ''))
    if g or 'cathedrale-hd' in img['src']:
        if g: b = f'{r}images/ouverture/{g}'; a = f'src="{b}-1600.webp" srcset="{b}-900.webp 900w, {b}-1600.webp 1600w"'; h = 1067
        else: b = img['src'][:-5]; a = f'src="{b}.webp" srcset="{b}.w800.webp 800w, {b}.w1200.webp 1200w, {b}.webp 1800w"'; h = 1060
        return f'''<section class="mz-ouvre" aria-labelledby="{ident}">
    <div class="mz-ouvre__ph"><img {a} sizes="(max-width: 860px) 150vw, 100vw" alt="{alt}" width="1600" height="{h}" fetchpriority="high" decoding="async"></div>
    <div class="mz-ouvre__in">{copie}</div>
    {credit(img['src'], lang)}
  </section>'''
    ss = f' srcset="{img["srcset"]}" sizes="(max-width: 860px) 100vw, 560px"' if img.get('srcset') else ''
    return f'''<section class="mz-ouvre mz-ouvre--cadre" aria-labelledby="{ident}">
    <div class="mz-ouvre__in">{copie}</div>
    <div class="mz-ouvre__ph"><img src="{img['src']}"{ss} alt="{alt}" width="{img['width']}" height="{img['height']}" fetchpriority="high" decoding="async">{credit(img['src'], lang)}</div>
  </section>'''


def tete_interieure(t, r, extra=''):
    t = re.sub(r'<!-- type: service.*?-->\n?', '', t, count=1, flags=re.S)
    t = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', '', t); t = re.sub(r'<meta name="theme-color"[^>]*>', '<meta name="theme-color" content="#0b111d">\n<meta name="color-scheme" content="dark">', t)
    return t.replace('</head>', f'<link rel="stylesheet" href="{r}assets/maison.css?v={VERSION}">\n{extra}</head>', 1)


def typo_page(t, lang):
    """Mêmes espaces insécables que sur l'accueil, dans le contenu de la page seulement (jamais dans un script)."""
    i, j = t.index('<main'), t.index('</main>'); m = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', t[i:j], flags=re.S)
    return t[:i] + ''.join(x if x.startswith(('<script', '<style')) else typo(x, lang) for x in m) + t[j:]


def boutons_de(bloc, r, lang):
    return [(a['href'], re.sub(r'<svg.*?</svg>', '', dedans(a), flags=re.S).strip()) for a in bloc.select('a.btn')]


def page_kit(f):
    t = lis(f); lang = 'en' if f.startswith('en/') else 'fr'; r = '../' * f.count('/'); s = soupe(t)
    autre = s.select_one('.nav__lang')['href']
    t = re.sub(r':root \{.*?\n\}', lambda m: PALETTE, t, count=1, flags=re.S)
    t = tete_interieure(t, r)
    t = re.sub(r'<body([^>]*)>', r'<body class="mz mz-int"\1>', t, count=1)
    t = t.replace('<main id="top">', '<main id="contenu">', 1)
    t = re.sub(r'<header class="nav">.*?</header>', lambda m: entete(f, lang, r, autre), t, count=1, flags=re.S)
    # ouverture avec photo
    i = t.find('<section class="hero hero--split"')
    if i > 0:
        j = t.index('</section>', i) + 10; b = soupe(t[i:j]); c = b.select_one('.hero-copy'); img = b.select_one('.hero-visual img')
        copie = dedans(c).replace('class="hero-notice"', 'class="mz-sur"'); t = t[:i] + ouverture(copie, img, r, lang=lang) + t[j:]
    # fin de page : la maison éclairée, avec le texte de la page ; puis le pied de page commun
    i = t.find('<footer class="footer')
    if i < 0: t = t.replace('</main>', '</main>\n<footer class="footer"></footer>', 1); i = t.index('<footer class="footer')  # pages de remerciement : elles n'ont pas de pied de page
    j = t.index('</footer>', i) + 9; b = soupe(t[i:j]); cta = b.select_one('.closing__cta'); scene = ''
    if cta:
        l = boutons_de(cta, r, lang); l = [(h, MOTS[lang]['cta2'] if x == MOTS[lang]['cta'] else x) for h, x in l]
        scene = typo(scene_fin(dedans(cta.h2), dedans(cta.p), l + [('tel:+33770883162', '07&nbsp;70&nbsp;88&nbsp;31&nbsp;62')], r), lang) + '\n'
    t = t[:i] + scene + pied(lang, r) + t[j:]
    t = re.sub(r'<nav class="qc".*?</nav>', lambda m: rapide(lang), t, count=1, flags=re.S)
    t = re.sub(r'(<script src="[^"]*gardea\.js[^"]*" defer></script>)', lambda m: m.group(1) + f'\n<script src="{r}assets/maison.js?v={VERSION}" defer></script>', t, count=1)
    return liens_locaux(nettoie_tete(typo_page(t, lang)), r, lang)


def page_ancienne(f):
    t = lis(f); lang = 'en' if f.startswith('en/') else 'fr'; r = '../' * f.count('/'); s = soupe(t)
    autre = s.select_one(f'.lang-sw a[lang={"en" if lang == "fr" else "fr"}]')['href']
    t = tete_interieure(t, r); t = re.sub(r'<body([^>]*)>', r'<body class="mz mz-int mz-anc"\1>', t, count=1)
    t = re.sub(r'<div class="progress" id="progress"[^>]*></div>\s*<a href="#contenu" class="skip">[^<]*</a>', '', t, count=1)
    t = re.sub(r'<header class="nav" id="nav">.*?</header>', lambda m: entete(f, lang, r, autre), t, count=1, flags=re.S)
    i = t.find('<section class="cta-sec"'); scene = ''
    if i > 0:
        j = t.index('</section>', i) + 10; b = soupe(t[i:j]); l = boutons_de(b, r, lang)
        scene = typo(scene_fin(dedans(b.h2), dedans(b.select_one('.cta-band p')), l, r), lang) + '\n'; t = t[:i] + t[j:]
    t = re.sub(r'<footer class="site-foot">.*?</footer>', lambda m: scene + pied(lang, r), t, count=1, flags=re.S)
    t = re.sub(r'<div class="sticky-cta".*?</div>', lambda m: rapide(lang), t, count=1, flags=re.S)
    t = re.sub(r'(<script src="[^"]*assets/site\.js[^"]*"></script>)', lambda m: m.group(1) + f'\n<script src="{r}assets/maison.js?v={VERSION}" defer></script>', t, count=1)
    return liens_locaux(nettoie_tete(typo_page(t, lang)), r, lang)


def toutes():
    n = {'kit': 0, 'ancienne': 0}
    for p in sorted(DOCS.rglob('*.html')):
        f = p.relative_to(DOCS).as_posix()
        if f in ('index.html', 'en/index.html') or f in EXCLUES or '<main' not in lis(f): continue
        genre = 'kit' if 'site-kit.min.css' in lis(f) else 'ancienne'; x = page_kit(f) if genre == 'kit' else page_ancienne(f)
        (SORTIE / f).parent.mkdir(parents=True, exist_ok=True); (SORTIE / f).write_text(x, encoding='utf-8'); n[genre] += 1
    print(n)
