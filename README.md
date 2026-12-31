# Le Mans Conciergerie : nouveau site

Site d'une page, écrit à la main (HTML, CSS, JavaScript), sans bibliothèque ni suivi.
En ligne : https://lmc-apercu.github.io (indépendant du site officiel, non référencé).

- `index.html` : la page d'accueil et tout son contenu
- `assets/style.css` : couleurs, tailles, mise en page
- `assets/app.js` : visite de la maison au défilement (caméra, pièces, heure), répartition des tâches, calcul du mois, prix selon la demande, formulaire
- `mentions-legales.html`, `cgv.html`, `confidentialite.html`, `404.html`

Tarifs : à changer dans `index.html` (textes) et dans `assets/app.js` (`TAUX` et `MENAGE`).
Police : Archivo, licence SIL Open Font (`assets/OFL.txt`).

## Le nouveau design, page par page, en deux versions

Aperçus non référencés, sans mesure d'audience. La version 1 est publiée sur le site officiel depuis le 31/12/2026.

- Version 1, `nouveau-site/` : https://lmc-apercu.github.io/nouveau-site/ : au début, le film avance quand on fait défiler la page. **C’est la version retenue.**
- Version 2, `nouveau-site-court/` : https://lmc-apercu.github.io/nouveau-site-court/ : le film se joue tout seul en dix secondes, puis les sept étapes tiennent sur un écran ; le reste est identique

Les textes, les prix, les avis et le formulaire viennent des pages du site officiel. Le générateur `outils/nouveau-site/construit.py` les habille avec le nouveau design :

    python3 outils/nouveau-site/construit.py <dossier docs du site officiel> nouveau-site
    python3 outils/nouveau-site/construit.py <dossier docs du site officiel> nouveau-site-court --court
    python3 outils/nouveau-site/construit.py <dossier docs du site officiel> <copie de ce dossier> --officiel

Le dossier lu est celui des anciennes pages du site officiel (commit `042b01f`), pas celui des nouvelles. `--officiel` fait la version du vrai site : adresses, mesures d'audience et bandeau cookies compris.

- `maison.css`, `accueil.css`, `interieur.css` : couleurs, tailles, mise en page (partout, accueil, pages intérieures) ; `court.css` : le début de la version 2
- `maison.js` : moteur des animations et menu ; `accueil.*.js` : film, calculateur, avis ; `court.js` : le film de la version 2
- photos de la maison de Mulsanne : `nouveau-site/images/maison-mulsanne-*.webp` (celles en `-1200` ne servent plus)
- `film-court/` : fabrique les deux vidéos de la version 2 à partir des images du film
- il faut Python 3 avec `beautifulsoup4` et `lxml`

Police ajoutée : Newsreader, licence SIL Open Font (`nouveau-site/assets/fonts/OFL-Newsreader.txt`).
