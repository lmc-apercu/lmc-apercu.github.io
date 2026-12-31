  /* ---- calculateur : tout reste dans le navigateur ---- */
  $$('[data-mz-calc]').forEach(f => {
    const n = v => new Intl.NumberFormat(EN ? 'en-GB' : 'fr-FR').format(v).replace(/\s/g, '\u00a0');
    const eur = v => { const a = n(Math.abs(v)); return (v < 0 ? '−' : '') + (EN ? '€' + a : a + '\u00a0€'); };
    const prix = $('[name=prix]', f), nuits = $('[name=nuits]', f), sejours = $('[name=sejours]', f);
    const met = (k, v) => { const e = $(`[data-k=${k}]`, f); if (e && e.textContent !== v) e.textContent = v; };
    const cours = {}, roule = (k, v, ecrit) => { // le nombre glisse jusqu'à sa nouvelle valeur ; la valeur juste est écrite à la fin
      const e = $(`[data-k=${k}]`, f), c = cours[k]; if (!c || !anime || !pret) { cours[k] = { v, but: v }; met(k, ecrit(v)); return; } if (c.but === v) return; const de = c.v, t0 = performance.now(); c.but = v; const jeton = (c.n = (c.n || 0) + 1);
      const pas = t => { if (c.n !== jeton) return; const x = borne((t - t0) / 420), y = x < 1 ? Math.round(de + (v - de) * (1 - (1 - x) ** 3)) : v; c.v = y; e.textContent = ecrit(y); if (x < 1) requestAnimationFrame(pas); }; requestAnimationFrame(pas);
    };
    const parts = $$('.mz-barre i', f); let pret = false;
    const calcule = () => {
      if (+sejours.value > +nuits.value) sejours.value = nuits.value; // un séjour dure au moins une nuit
      const total = prix.value * nuits.value, com = Math.round(total * .15), men = $('[name=type]:checked', f).value * sejours.value;
      const voyageur = $('[name=menage]:checked', f).value === 'voyageurs';
      [prix, nuits, sejours].forEach(e => e.style.setProperty('--p', ((e.value - e.min) / (e.max - e.min) * 100).toFixed(1) + '%'));
      met('prix', eur(+prix.value)); met('nuits', nuits.value); met('sejours', sejours.value);
      roule('loyers', total, eur); roule('com', com, v => '−\u00a0' + eur(v)); roule('men', men, v => (voyageur ? '' : '−\u00a0') + eur(v)); if (pret) met('men', (voyageur ? '' : '−\u00a0') + eur(cours.men.v));
      met('mentexte', voyageur ? f.dataset.voyageurs : f.dataset.moi); roule('reste', total - com - (voyageur ? 0 : men), eur);
      [Math.max(0, total - com - (voyageur ? 0 : men)), com, voyageur ? 0 : Math.min(men, total - com)].forEach((v, i) => { parts[i].style.setProperty('--v', total ? v : i ? 0 : 1); parts[i].style.display = v || !i ? '' : 'none'; });
    };
    f.addEventListener('input', calcule); f.addEventListener('change', calcule); f.addEventListener('submit', e => e.preventDefault()); calcule(); pret = true;
  });

