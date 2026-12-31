
  /* ---------- la vraie maison : la photo s'ouvre jusqu'aux bords, puis les pièces défilent ---------- */
  const g = $('.mz-vraie__g');
  if (g && anime) {
    const fig = $('.mz-vraie__f', g), im = $('img', fig), txt = $('.mz-vraie__t', g), vue = $('.mz-vraie__s', g), rangee = $('.mz-vraie__r'), ligne = $('.mz-vraie__l'), large = matchMedia('(min-width:861px)');
    scene(g, (s, e) => {
      const p = entre(e.y, s.haut - e.H * .55, s.haut + (s.h - vue.offsetHeight) * .62), o = lisse(p), t = lisse(entre(p, .74, 1)), petit = 1 - o;
      fig.style.clipPath = `inset(${(petit * 5).toFixed(2)}% ${(petit * (large.matches ? 26 : 8)).toFixed(2)}% ${(petit * (large.matches ? 27 : 38)).toFixed(2)}% round ${(petit * 28).toFixed(1)}px)`; im.style.transform = `scale(${(1.28 - .24 * o).toFixed(4)})`; fig.style.setProperty('--t', t.toFixed(3)); txt.style.opacity = t.toFixed(3); txt.style.transform = `translateY(${((1 - t) * 60).toFixed(1)}px)`;
    });
    scene(rangee, (s, e) => { if (!large.matches) { ligne.style.transform = ''; return; } const d = Math.max(0, ligne.scrollWidth - e.L); ligne.style.transform = `translateX(${(-d * entre(e.y + e.H, s.haut + s.h * .35, s.haut + e.H * .92 + s.h * .2)).toFixed(1)}px)`; });
  }

  /* ---------- les avis : chaque carte recouvre la précédente, qui recule ---------- */
  const cartes = $$('.mz-avis__c');
  if (cartes.length && anime) scene($('.mz-avis'), () => { const h = cartes.map(c => c.getBoundingClientRect()); cartes.forEach((c, i) => { let r = 0; for (let k = i + 1; k < cartes.length; k++) r += entre(h[k].top, h[i].bottom, h[i].top + 20); $('figure', c).style.transform = `scale(${(1 - r * .035).toFixed(4)})`; }); });

  /* ---------- quatre étapes : le fil doré se trace, chaque image s'anime en arrivant ---------- */
  const etapes = $('.mz-etapes__l');
  if (etapes && anime) scene(etapes, (s, e) => { etapes.style.setProperty('--v', entre(e.y + e.H * .62, s.haut, s.haut + s.h).toFixed(4)); });
  $$('.mz-etape__v').forEach(v => { if (anime) vu(v, () => v.classList.add('est-vu'), .35); });

  /* ---------- avant / après ---------- */
  $$('.mz-cmp__cadre').forEach(c => {
    const r = $('input', c); let touche = false; const pose = v => c.style.setProperty('--pos', v + '%');
    r.addEventListener('input', () => { touche = true; pose(r.value); }); if (!anime) return;
    vu(c, () => { // une seule fois : le curseur glisse pour montrer qu'il se déplace
      const pts = [[0, 50], [500, 22], [1300, 78], [1900, 50]], doux = x => x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2; let t0 = 0;
      const pas = t => { if (touche) return; if (!t0) t0 = t; const d = t - t0, i = pts.findIndex(p => p[0] > d); if (i === -1) { pose(50); r.value = 50; return; } const [ta, va] = pts[i - 1], [tb, vb] = pts[i], v = va + (vb - va) * doux((d - ta) / (tb - ta)); pose(v.toFixed(1)); r.value = Math.round(v); requestAnimationFrame(pas); };
      setTimeout(() => requestAnimationFrame(pas), 400);
    }, .5);
  });

  /* ---------- 24 Heures : une photo de nuit en pose longue, qui bouge : phares blancs, feux rouges, grande roue au loin ---------- */
  const nuit = $('.mz-h24 canvas');
  if (nuit) {
    const x = nuit.getContext('2d'), sec = nuit.parentElement, fond = document.createElement('canvas'), fx = fond.getContext('2d'); let L = 0, H = 0, r = 1, t = 0, U = 1, tel = false; const autos = [], flous = [];
    let graine = 7; const alea = () => (graine = (graine * 16807) % 2147483647) / 2147483647, hasard = (a, b) => a + alea() * (b - a);
    // la piste vue du bord : p = 0 au fond, p = 1 devant nous ; voie = place sur la largeur (-1 à 1)
    const piste = (p, voie) => { const z = 1 / (1 + 11 * (1 - p)), k = (z - 1 / 12) / (11 / 12), virage = Math.sin(borne(p) * 2.5) * (1 - k); const cx = tel ? L * (.72 - .42 * virage + .30 * k) : L * (.77 - .28 * virage + .17 * k), cy = H * (tel ? .60 : .47) + H * (tel ? .42 : .56) * k; return [cx + voie * U * (.018 + k * .62), cy - Math.abs(voie) * k * H * .012, .05 + k]; };
    const lueur = (c, a, b, R, coul, force) => { const g = c.createRadialGradient(a, b, 0, a, b, R); g.addColorStop(0, `rgba(${coul},${force})`); g.addColorStop(.18, `rgba(${coul},${force * .38})`); g.addColorStop(.5, `rgba(${coul},${force * .08})`); g.addColorStop(1, `rgba(${coul},0)`); c.fillStyle = g; c.fillRect(a - R, b - R, R * 2, R * 2); };
    const neuve = (p, i) => { const rouge = i % 5 > 2; return { p, rouge, voie: rouge ? hasard(.18, .78) : hasard(-.8, -.16), v: hasard(.00017, .0003), l: hasard(.16, .34), e: hasard(.014, .02), coul: rouge ? '255,52,34' : i % 3 ? '236,243,255' : '255,221,150' }; };
    const decor = () => { // ce qui ne bouge pas est peint une seule fois
      graine = 7; flous.length = 0; const horizon = H * (tel ? .60 : .47); fond.width = L * r; fond.height = H * r; fx.setTransform(r, 0, 0, r, 0, 0);
      const ciel = fx.createLinearGradient(0, 0, 0, horizon); ciel.addColorStop(0, '#070b15'); ciel.addColorStop(.62, '#101a30'); ciel.addColorStop(1, '#3a2c3a'); fx.fillStyle = ciel; fx.fillRect(0, 0, L, horizon + 2);
      const sol = fx.createLinearGradient(0, horizon, 0, H); sol.addColorStop(0, '#0a0d14'); sol.addColorStop(1, '#05070c'); fx.fillStyle = sol; fx.fillRect(0, horizon, L, H - horizon);
      fx.fillStyle = '#06090f'; fx.beginPath(); fx.moveTo(0, horizon + 3); for (let i = 0; i <= 90; i++) fx.lineTo(L * i / 90, horizon - H * (.014 + .030 * alea() * (.5 + .5 * Math.sin(i * .23)) + .012 * Math.sin(i * .11 + 2))); fx.lineTo(L, horizon + 3); fx.fill();
      const bord = v => { for (let i = 0; i <= 60; i++) { const [a, b] = piste(i / 60 * 1.04, v); i ? fx.lineTo(a, b) : fx.moveTo(a, b); } };
      fx.fillStyle = '#10151f'; fx.beginPath(); bord(-1); for (let i = 60; i >= 0; i--) { const [a, b] = piste(i / 60 * 1.04, 1); fx.lineTo(a, b); } fx.fill();
      fx.lineCap = 'butt'; [-1, 1].forEach(v => { for (let i = 0; i < 80; i++) { const p = 1 - (1 - i / 80) ** 1.7, q = 1 - (1 - (i + 1) / 80) ** 1.7, a = piste(p * 1.04, v), b = piste(q * 1.04, v); fx.strokeStyle = i % 2 ? `rgba(150,38,34,${.12 + .5 * p})` : `rgba(205,208,214,${.10 + .42 * p})`; fx.lineWidth = Math.max(.6, a[2] * U * .022); fx.beginPath(); fx.moveTo(a[0], a[1]); fx.lineTo(b[0], b[1]); fx.stroke(); } });
      for (let i = 0; i < (tel ? 22 : 46); i++) flous.push({ a: L * hasard(tel ? .02 : .38, 1.02), b: horizon - H * hasard(.004, .052), R: hasard(5, tel ? 13 : 20), o: hasard(.10, .34), c: ['255,205,120', '255,232,190', '255,120,84', '150,190,255'][Math.floor(alea() * 3.6)], f: hasard(0, 6.3) });
      autos.length = 0; for (let i = 0; i < (tel ? 11 : 17); i++) autos.push(neuve(i / (tel ? 11 : 17) * 1.3, i));
    };
    const taille = () => { r = Math.min(devicePixelRatio || 1, 1.75); L = sec.offsetWidth; H = sec.offsetHeight; tel = L < 700; U = Math.max(L, 620); nuit.width = L * r; nuit.height = H * r; decor(); };
    const peint = dt => {
      t += dt; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.drawImage(fond, 0, 0); x.setTransform(r, 0, 0, r, 0, 0); x.globalCompositeOperation = 'lighter';
      flous.forEach(f => { x.beginPath(); x.arc(f.a, f.b, f.R, 0, 6.3); x.fillStyle = `rgba(${f.c},${(f.o * (.8 + .2 * Math.sin(t * .0011 + f.f))).toFixed(3)})`; x.fill(); });
      // la grande roue
      const R = Math.min(H * .17, L * .19), rx = L * (tel ? .74 : .88), ry = H * (tel ? .60 : .47) - R * 1.02, ang = t * .00007; x.lineWidth = 1; x.strokeStyle = 'rgba(255,214,140,.16)'; x.beginPath(); x.arc(rx, ry, R, 0, 6.3); x.moveTo(rx + R * .9, ry); x.arc(rx, ry, R * .9, 0, 6.3); for (let i = 0; i < 12; i++) { const a = ang + i * Math.PI / 6; x.moveTo(rx, ry); x.lineTo(rx + Math.cos(a) * R, ry + Math.sin(a) * R); } x.moveTo(rx - R * .42, ry + R * 1.06); x.lineTo(rx, ry); x.lineTo(rx + R * .42, ry + R * 1.06); x.stroke();
      for (let i = 0; i < 48; i++) { const a = ang + i * Math.PI / 24, c = i % 4 ? '255,214,140' : '255,246,226', s = i % 4 ? 1.5 : 2.6; x.fillStyle = `rgba(${c},${(.55 + .4 * Math.sin(t * .0022 - i * .52)).toFixed(3)})`; x.beginPath(); x.arc(rx + Math.cos(a) * R, ry + Math.sin(a) * R, s, 0, 6.3); x.fill(); }
      // les voitures : chacune laisse une longue traînée de lumière
      autos.forEach((a, i) => {
        a.p += a.v * dt; if (a.p > 1 + a.l + .12) autos[i] = a = neuve(-.02, i + Math.floor(alea() * 5)); const pos = p => a.rouge ? 1.02 - p : p, n = tel ? 18 : 26;
        [-1, 1].forEach(k => {
          let A = null; for (let j = 0; j <= n; j++) { const p = a.p - a.l * j / n; if (p < 0 || p > 1.05) { A = null; continue; } const [bx, by, z] = piste(pos(p), a.voie), B = [bx + k * a.e * U * z, by, z]; if (A) { const f = (1 - j / n) ** 1.5; x.lineCap = 'butt'; x.strokeStyle = `rgba(${a.coul},${(f * .16).toFixed(3)})`; x.lineWidth = Math.max(1.4, z * U * .026); x.beginPath(); x.moveTo(A[0], A[1]); x.lineTo(B[0], B[1]); x.stroke(); x.strokeStyle = `rgba(${a.coul},${(f * .85).toFixed(3)})`; x.lineWidth = Math.max(.7, z * U * .0062); x.beginPath(); x.moveTo(A[0], A[1]); x.lineTo(B[0], B[1]); x.stroke(); } A = B; }
          if (a.p > 0 && a.p < 1.05) { const [bx, by, z] = piste(pos(a.p), a.voie), px = bx + k * a.e * U * z; lueur(x, px, by, Math.max(5, z * U * (a.rouge ? .075 : .13)), a.coul, .95); if (k > 0) { x.save(); x.translate(bx, by + z * U * .03); x.scale(1, .28); lueur(x, 0, 0, Math.max(6, z * U * .2), a.coul, a.rouge ? .16 : .26); x.restore(); } }
        });
      });
    };
    scene(sec, (s, e, pres) => { if (!L) taille(); if (pres) peint(anime ? e.dt : 0); return pres && anime; }, { marge: .02, mesure: () => { if (sec.offsetWidth !== L || Math.abs(sec.offsetHeight - H) > 2) taille(); } });
    if (!anime) { taille(); peint(0); }
  }
})();
