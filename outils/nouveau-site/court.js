  /* ---------- le film : il se joue tout seul une fois, pendant qu'on lit le titre ; la page défile normalement ---------- */
  const bref = $('.mz-bref');
  if (bref && anime) {
    const image = $('.mz-bref__image', bref), cadre = $('.mz-film__cadre', bref), fixe = $('picture img', cadre), film = $('video', cadre), net = $('.mz-film__net', cadre), eclair = $('.mz-film__eclair', bref);
    const points = $$('.mz-film__points i', bref), compteur = $('[data-points]', bref), colonnes = $$('.mz-heure i', bref), noms = $$('.mz-bref__nom>span', bref), reperes = $$('.mz-bref__temps a', bref);
    const bouton = $('.mz-bref__b', bref), mot = $('span', bouton), message = $('.mz-bref__msg', bref), haut = matchMedia('(max-aspect-ratio:1/1)'), dossier = bref.dataset.dossier, TEMPS = JSON.parse(bref.dataset.temps);
    const DEBUTS = [0, 20, 90, 132, 165, 171, 177, 207]; // première image de chaque étape, puis la dernière image
    const PALIERS = [0, 42, 90, 132, 165, 177, 207], MINUTES = [660, 675, 720, 810, 840, 870, 960]; // l'heure de l'horloge au mur, à ces images-là
    const suit = (x, X, Y) => { let i = 1; while (i < X.length - 1 && x > X[i]) i++; return Y[i - 1] + (Y[i] - Y[i - 1]) * (X[i] > X[i - 1] ? entre(x, X[i - 1], X[i]) : 1); };
    let k = '', T = null, debuts = [], pret = false, visible = true, arrete = false, fini = false, joue = false, secours = false, horloge = 0, ici = -1, affichee = '', photo = false, nets = {}, minuterie = 0;
    const quand = n => { let i = T.f.length - 1; while (i > 0 && T.f[i] > n) i--; return i === T.f.length - 1 ? T.t[i] : T.t[i] + (n - T.f[i]) / (T.f[i + 1] - T.f[i]) * (T.t[i + 1] - T.t[i]); }; // moment où l'image n est passée
    const temps = () => fini ? T.t[T.t.length - 1] : secours ? horloge : film.currentTime;

    /* images fixes en haute définition : la dernière à la fin du film, et toutes si le téléphone refuse la vidéo (économie d'énergie) */
    const nette = n => {
      if (nets[n]) return nets[n]; const g = devicePixelRatio * cadre.clientWidth, im = new Image(), l = k === 'haut' ? (g > 800 ? 1080 : 720) : (g > 1400 ? 1920 : 1280);
      im.alt = ''; im.decoding = 'async'; im.src = `${dossier}${k}-${String(n * 10).padStart(4, '0')}-${l}.webp`; net.append(im); return (nets[n] = im);
    };
    const etat = () => { const e = fini ? 'revoir' : arrete ? 'lire' : 'pause'; if (bouton.dataset.etat !== e) { bouton.dataset.etat = e; mot.textContent = bouton.dataset[e]; bouton.setAttribute('aria-label', bouton.dataset[e + 'Film']); } };
    const format = () => { // téléphone tenu droit ou écran large : ce n'est pas le même film
      const n = haut.matches ? 'haut' : 'large'; if (n === k) return; const f = T ? suit(temps(), T.t, T.f) : 0;
      k = n; T = TEMPS[k]; debuts = DEBUTS.map(quand); net.textContent = ''; nets = {}; film.classList.remove('est-la'); film.src = `${dossier}film-court-${k}.mp4?v=${bref.dataset.v}`;
      if (fini) nette(207).classList.add('est-la'); else if (f > 0) { horloge = quand(f); film.currentTime = horloge; }
    };
    const regle = () => {
      const doit = pret && visible && !document.hidden && !arrete && !fini; etat(); if (doit === joue) return; joue = doit;
      if (!doit) { if (!secours) film.pause(); return; }
      if (!secours) { const p = film.play(); if (p) p.catch(e => { if (e.name !== 'AbortError') { secours = true; horloge = film.currentTime || 0; reveille(); } }); }
      reveille();
    };
    const montre = x => {
      const f = suit(x, T.t, T.f), mn = Math.round(suit(f, PALIERS, MINUTES) / 5) * 5, hm = String(Math.floor(mn / 60)).padStart(2, '0') + String(mn % 60).padStart(2, '0');
      if (hm !== affichee) { affichee = hm; [...hm].forEach((c, i) => colonnes[i].style.setProperty('--n', c)); }
      let n = 0; for (let i = 1; i < 7; i++) if (x >= debuts[i]) n = i;
      if (n !== ici) { ici = n; noms.forEach((m, i) => m.classList.toggle('est-la', i === n)); reperes.forEach((r, i) => r.classList.toggle('est-la', i === n)); }
      reperes.forEach((r, i) => r.style.setProperty('--v', entre(x, debuts[i], debuts[i + 1]).toFixed(3)));
      const c = n > 4 ? points.length : n < 4 ? 0 : Math.round(points.length * entre(x, debuts[4] + .06, debuts[5] - .3)); points.forEach((p, i) => p.classList.toggle('est-la', n === 4 && i < c)); if (compteur.textContent !== String(c)) compteur.textContent = c;
      if (!photo && x >= debuts[5] + .1) { photo = true; if (!fini) { eclair.animate([{ opacity: 0 }, { opacity: .9, offset: .16 }, { opacity: 0 }], { duration: 620, easing: 'ease-out' }); clearTimeout(minuterie); minuterie = setTimeout(() => message.classList.add('est-la'), 420); } }
      if (secours) { let m = 0; PALIERS.forEach((p, i) => { if (f >= p - (i ? (p - PALIERS[i - 1]) * .45 : 0)) m = i; }); PALIERS.forEach((p, i) => { if (Math.abs(i - m) < 2) nette(p).classList.toggle('est-la', i === m); else if (nets[p]) nets[p].classList.remove('est-la'); }); }
      else if (n > 3) nette(207);
    };
    const finit = () => { fini = true; nette(207).classList.add('est-la'); montre(temps()); clearTimeout(minuterie); minuterie = setTimeout(() => message.classList.remove('est-la'), k === 'haut' ? 1400 : 3200); regle(); }; // sur téléphone, le message cache un peu le lit : il s'efface plus vite

    scene(bref, (s, e) => {
      const v = e.y < s.h * .7; if (v !== visible) { visible = v; regle(); }
      image.style.translate = `0 ${(borne(e.y, 0, s.h) * .14).toFixed(1)}px`; // l'image s'éloigne un peu moins vite que le texte
      if (!T) return false; if (secours && joue) horloge += e.dt / 1000;
      if (!secours && joue && film.readyState > 2 && !film.seeking && film.currentTime > .02) film.classList.add('est-la');
      const x = temps(); montre(x); if (joue && x >= T.t[T.t.length - 1]) finit(); return joue;
    }, { marge: 0 });
    film.addEventListener('ended', () => { if (!fini) finit(); }); film.addEventListener('error', () => { if (film.src) { secours = true; reveille(); } });
    document.addEventListener('visibilitychange', regle); haut.addEventListener('change', () => { if (!T) return; joue = false; format(); regle(); reveille(); });

    bouton.addEventListener('click', () => {
      if (!T) format(); pret = true;
      if (fini) { fini = photo = arrete = false; clearTimeout(minuterie); message.classList.remove('est-la'); film.classList.remove('est-la'); Object.values(nets).forEach(x => x.classList.remove('est-la')); horloge = 0; film.currentTime = 0; } else arrete = !arrete;
      if (!arrete && secours) { secours = false; Object.values(nets).forEach(x => x.classList.remove('est-la')); film.currentTime = horloge; } // un geste du visiteur suffit à débloquer la vidéo
      regle(); reveille();
    });

    // la vidéo est demandée après la première image, et commence quand le titre est posé ; en économie de données, elle attend un appui sur « Lire »
    const arrivee = performance.now(), eco = navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
    const prepare = () => { if (T) return; format(); if (visible) film.load(); setTimeout(() => { pret = true; regle(); }, Math.max(0, 1500 - (performance.now() - arrivee))); };
    if (eco) { arrete = true; etat(); } else if (fixe.complete) prepare(); else ['load', 'error'].forEach(n => fixe.addEventListener(n, prepare, { once: true }));
  }

