# Le Mans Conciergerie : nouveau site

Site d'une page, écrit à la main (HTML, CSS, JavaScript), sans bibliothèque ni suivi.
En ligne : https://lmc-apercu.github.io (indépendant du site officiel, non référencé).

- `index.html` : la page d'accueil et tout son contenu
- `assets/style.css` : couleurs, tailles, mise en page
- `assets/app.js` : visite de la maison au défilement (caméra, pièces, heure), répartition des tâches, calcul du mois, prix selon la demande, formulaire
- `mentions-legales.html`, `cgv.html`, `confidentialite.html`, `404.html`

Tarifs : à changer dans `index.html` (textes) et dans `assets/app.js` (`TAUX` et `MENAGE`).
Police : Archivo, licence SIL Open Font (`assets/OFL.txt`).

## `nouveau-site/` : le nouveau design, page par page

En ligne : https://lmc-apercu.github.io/nouveau-site/ (aperçu non référencé, sans mesure d'audience ; le site officiel n'est pas modifié).

Les textes, les prix, les avis et le formulaire viennent des pages du site officiel. Le générateur `outils/nouveau-site/construit.py` les habille avec le nouveau design :

    python3 outils/nouveau-site/construit.py <dossier docs du site officiel> nouveau-site

- `maison.css`, `interieur.css` : couleurs, tailles, mise en page (accueil, puis pages intérieures)
- `maison.js` : visite de la maison au défilement, menu, calculateur, avant/après, formulaire
- il faut Python 3 avec `beautifulsoup4` et `lxml`

Police ajoutée : Newsreader, licence SIL Open Font (`nouveau-site/assets/fonts/OFL-Newsreader.txt`).
