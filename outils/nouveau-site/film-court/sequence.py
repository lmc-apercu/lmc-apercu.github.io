"""Le film court de la version 2 : quelles images du film 3D montrer, et à quel moment.

    python3 sequence.py <images du film> <dossier de travail>

Les images du film (non rangées ici, elles sont trop lourdes) : large/0000.png … 2070.png et haut/0000.png … 2070.png.
Donne dans le dossier de travail les suites seqL et seqH, prêtes pour video.sh, et web/film-court.json, les repères de temps lus par court.js."""
import json, os, sys
from pathlib import Path
IMAGES, TRAVAIL = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
PAUSES = [(42, .22), (90, .3), (132, .3), (165, .3)]  # petits arrêts, le temps de lire l'étape


def suite(pas, ips, fin):
    L = []; n = lambda s: int(round(s * ips))
    def va(a, b):  # un passage : chaque image une seule fois
        while a < b - 1e-6: L.append(a); a += pas
    def etire(a, b, s):  # presque rien ne bouge (l'aiguille de l'horloge) : les images sont tenues
        m, p = n(s), int(round((b - a) / pas)); L.extend(a + pas * min(p - 1, int(i * p / m)) for i in range(m))
    a = 0
    for p, s in PAUSES: va(a, p); L.extend([p] * n(s)); a = p
    etire(165, 171, 1.35); etire(171, 177, 1.75); va(177, 207); L.extend([207] * n(fin)); return L


reperes = {}
for nom, dossier, pas, ips in (('large', 'seqL', 1, 30), ('haut', 'seqH', 1.5, 24)):
    L = suite(pas, ips, .1); d = TRAVAIL / dossier; d.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(L):
        x = d / f'{i:04d}.png'
        if x.is_symlink(): x.unlink()
        x.symlink_to(IMAGES / nom / f'{round(f * 10):04d}.png')
    T, F = [0], [0]
    for p in (42, 90, 132, 165, 171, 177, 207):
        T.append(round(L.index(p) / ips, 3)); F.append(p)
        if p in (42, 90, 132, 165): T.append(round((len(L) - L[::-1].index(p)) / ips - .001, 3)); F.append(p)
    reperes[nom] = dict(t=T, f=F); print(nom, len(L), 'images', round(len(L) / ips, 2), 's')
(TRAVAIL / 'web').mkdir(exist_ok=True); (TRAVAIL / 'web/film-court.json').write_text(json.dumps(reperes, separators=(',', ':')))
