/* Le Mans Conciergerie : menu et en-tête (toutes les pages), puis la visite, le calculateur et le formulaire de l'accueil.
   Sans JavaScript, tout le contenu reste lisible. Avec « réduire les animations », rien ne bouge. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = document.documentElement, calme = matchMedia('(prefers-reduced-motion: reduce)');
  const EN = /^en/i.test(html.lang), borne = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

  /* ---- en-tête et menu du téléphone ---- */
  const nav = $('.mz-nav'), burger = $('.mz-burger'), menu = $('.mz-menu');
  if (nav && burger && menu) {
    const reste = () => $$('main, footer, .mz-qc, .mz-dots, .mz-passer');
    const ouvre = oui => {
      nav.classList.toggle('est-ouvert', oui); html.classList.toggle('mz-fige', oui);
      burger.setAttribute('aria-expanded', String(oui)); burger.setAttribute('aria-label', oui ? burger.dataset.ferme : burger.dataset.ouvre);
      reste().forEach(e => { e.inert = oui; });
    };
    burger.addEventListener('click', () => ouvre(!nav.classList.contains('est-ouvert')));
    menu.addEventListener('click', e => { if (e.target.closest('a')) ouvre(false); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('est-ouvert')) { ouvre(false); burger.focus(); } });
    matchMedia('(min-width:981px)').addEventListener('change', e => { if (e.matches) ouvre(false); });
  }

  /* ---- ce qui dépend du défilement, sans travail quand la page est immobile ---- */
  const prog = $('.mz-prog'), qc = $('.mz-qc'), contact = $('#contact'), accueil = document.body.classList.contains('mz-home');
  const suit = () => {
    const y = scrollY, h = innerHeight;
    if (nav) nav.classList.toggle('est-bas', y > 40);
    if (prog) prog.style.transform = `scaleX(${borne(y / Math.max(1, html.scrollHeight - h)).toFixed(4)})`;
    if (qc && accueil) { // sur l'accueil, la barre « Appeler / WhatsApp » arrive après la visite et laisse la place au formulaire
      const r = contact.getBoundingClientRect(), prix = $('#tarifs').getBoundingClientRect();
      qc.classList.toggle('est-cache', prix.top > h * .7 || (r.top < h * .75 && r.bottom > h * .4));
    }
  };
  let prevu = 0;
  const demande = () => { if (!prevu) prevu = requestAnimationFrame(() => { prevu = 0; suit(); }); };
  addEventListener('scroll', demande, { passive: true }); addEventListener('resize', demande, { passive: true }); suit();

  if (!accueil) return;

  /* ---- offre de lancement (retirée après sa date) et année ---- */
  const fin = document.body.dataset.offreFin;
  if (!fin || new Date() > new Date(fin + 'T23:59:59')) $$('[data-offre-lancement]').forEach(b => b.remove());
  $$('[data-year]').forEach(e => { e.textContent = new Date().getFullYear(); });

  /* ---- la visite : les photos se fondent et s'approchent au fil du défilement ---- */
  const scene = $('.mz-stage');
  if (scene) {
    const ph = $$('.mz-ph', scene), secs = $$('[data-scene]'), dots = $$('.mz-dots a'), apres = $('#tarifs');
    const passer = $('.mz-passer'), reperes = $('.mz-dots'), cartes = $$('.mz-verre', scene.parentNode).filter(c => c.closest('.mz-piece'));
    const gene = () => { // « Passer la visite » s'efface quand un panneau passe dessous
      const p = passer.getBoundingClientRect();
      return cartes.some(c => { const r = c.getBoundingClientRect(); return r.top < p.bottom + 12 && r.bottom > p.top - 12 && r.left < p.right + 12 && r.right > p.left - 12; });
    };
    let hauts = [], bas = 0, H = 0, debutPrix = 0, hautContact = 0, y = scrollY, avant = 0, tourne = false;
    const charge = i => {
      const p = ph[i]; if (!p || p.dataset.vu) return; p.dataset.vu = '1';
      $$('[data-srcset]', p).forEach(e => { e.srcset = e.dataset.srcset; });
      const im = $('img', p); if (im.dataset.src) im.src = im.dataset.src;
    };
    const mesure = () => {
      H = innerHeight; const o = scrollY;
      hauts = secs.map(s => s.getBoundingClientRect().top + o);
      const d = secs[secs.length - 1].getBoundingClientRect(); bas = d.bottom + o;
      debutPrix = apres.getBoundingClientRect().top + o; hautContact = contact.getBoundingClientRect().top + o;
    };
    const montre = (n, opacite, taille) => {
      const p = ph[n], oui = opacite > 0; p.style.opacity = opacite; p.style.visibility = oui ? 'visible' : 'hidden';
      const im = $('img', p); im.style.willChange = oui ? 'transform' : ''; if (oui && !calme.matches) im.style.transform = `scale(${taille.toFixed(4)})`;
    };
    const dessine = () => {
      if (y + H > hautContact - 60) { // le contact : on est ressorti, la maison est éclairée derrière le formulaire
        const t = borne((y + H - hautContact) / (H * 1.6)); charge(0);
        ph.forEach((_, n) => montre(n, n ? 0 : 1, 1.14 - t * .1));
      } else if (y < debutPrix) {
        const milieu = y + H / 2; let i = 0;
        while (i < secs.length - 1 && milieu >= hauts[i + 1]) i++;
        const fini = i < secs.length - 1 ? hauts[i + 1] : bas, t = borne((milieu - hauts[i]) / Math.max(1, fini - hauts[i]));
        let x = i < ph.length - 1 ? borne((t - .68) / .32) : 0; x = x * x * (3 - 2 * x);
        charge(i); charge(i + 1); if (y > 40) charge(i + 2);
        ph.forEach((_, n) => montre(n, n === i ? 1 : n === i + 1 ? x : 0, n === i ? 1.02 + t * .2 + x * .25 : 1.18 - x * .16));
        const ici = x > .5 ? i + 1 : i;
        dots.forEach((d, n) => { d.classList.toggle('est-ici', n === ici); if (n === ici) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
      } else ph.forEach((_, n) => montre(n, 0, 1));
      const loin = y + H * .7 > debutPrix;
      if (reperes) reperes.classList.toggle('est-cache', loin);
      if (passer) passer.classList.toggle('est-cache', loin || y < H * .55 || gene());
    };
    const boucle = t => {
      const dt = Math.min(64, avant ? t - avant : 16), but = scrollY; avant = t;
      y = calme.matches ? but : y + (but - y) * (1 - Math.exp(-dt / 165));
      if (Math.abs(but - y) < .4) { y = but; dessine(); tourne = false; avant = 0; return; }
      dessine(); requestAnimationFrame(boucle);
    };
    const relance = () => { if (!tourne) { tourne = true; requestAnimationFrame(boucle); } };
    ph[0].dataset.vu = '1'; mesure(); y = scrollY; dessine();
    addEventListener('scroll', relance, { passive: true });
    addEventListener('resize', () => { mesure(); relance(); }, { passive: true });
    addEventListener('load', () => { mesure(); charge(1); relance(); });
    if ('ResizeObserver' in window) new ResizeObserver(() => { mesure(); relance(); }).observe($('main'));
  }

  /* ---- apparitions ---- */
  const rv = $$('.mz-rv');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      const repart = e.target.closest('.mz-piece'); // les panneaux de la visite apparaissent à chaque passage, le reste une fois
      if (e.isIntersecting) { e.target.classList.add('est-vu'); if (!repart) io.unobserve(e.target); } else if (repart) e.target.classList.remove('est-vu');
    }), { threshold: .15 });
    rv.forEach(e => io.observe(e));
  } else rv.forEach(e => e.classList.add('est-vu'));

  /* ---- déroulé heure par heure ---- */
  const tls = $$('.mz-tl');
  if (tls.length) {
    const trace = () => tls.forEach(tl => {
      const r = tl.getBoundingClientRect(), repere = innerHeight * .62;
      if (r.bottom < -200 || r.top > innerHeight + 200) return;
      tl.style.setProperty('--tl', borne((repere - r.top) / r.height).toFixed(3));
      $$('li', tl).forEach(li => li.classList.toggle('est-fait', li.getBoundingClientRect().top + 12 < repere));
    });
    let f = 0; addEventListener('scroll', () => { if (!f) f = requestAnimationFrame(() => { f = 0; trace(); }); }, { passive: true }); trace();
  }

  /* ---- avant / après ---- */
  $$('.mz-cmp__cadre').forEach(c => {
    const r = $('input', c); let touche = false; const pose = v => c.style.setProperty('--pos', v + '%');
    r.addEventListener('input', () => { touche = true; pose(r.value); });
    if (calme.matches || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(([e]) => { // une seule fois : le curseur glisse pour montrer qu'il se déplace
      if (!e.isIntersecting) return; io.disconnect();
      const pts = [[0, 50], [450, 26], [1150, 74], [1700, 50]], doux = x => x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2; let t0 = 0;
      const pas = t => {
        if (touche) return; if (!t0) t0 = t; const d = t - t0, i = pts.findIndex(p => p[0] > d);
        if (i === -1) { pose(50); r.value = 50; return; }
        const [ta, va] = pts[i - 1], [tb, vb] = pts[i], v = va + (vb - va) * doux((d - ta) / (tb - ta));
        pose(v.toFixed(1)); r.value = Math.round(v); requestAnimationFrame(pas);
      };
      setTimeout(() => requestAnimationFrame(pas), 350);
    }, { threshold: .55 });
    io.observe(c);
  });

  /* ---- calculateur : tout reste dans le navigateur ---- */
  $$('[data-mz-calc]').forEach(f => {
    const n = v => new Intl.NumberFormat(EN ? 'en-GB' : 'fr-FR').format(v).replace(/\s/g, '\u00a0');
    const eur = v => { const a = n(Math.abs(v)); return (v < 0 ? '−' : '') + (EN ? '€' + a : a + '\u00a0€'); };
    const prix = $('[name=prix]', f), nuits = $('[name=nuits]', f), sejours = $('[name=sejours]', f);
    const met = (k, v) => { const e = $(`[data-k=${k}]`, f); if (e && e.textContent !== v) e.textContent = v; };
    const calcule = () => {
      if (+sejours.value > +nuits.value) sejours.value = nuits.value; // un séjour dure au moins une nuit
      const total = prix.value * nuits.value, com = Math.round(total * .15), men = $('[name=type]:checked', f).value * sejours.value;
      const voyageur = $('[name=menage]:checked', f).value === 'voyageurs';
      [prix, nuits, sejours].forEach(e => e.style.setProperty('--p', ((e.value - e.min) / (e.max - e.min) * 100).toFixed(1) + '%'));
      met('prix', eur(+prix.value)); met('nuits', nuits.value); met('sejours', sejours.value);
      met('loyers', eur(total)); met('com', '−\u00a0' + eur(com)); met('men', voyageur ? eur(men) : '−\u00a0' + eur(men));
      met('mentexte', voyageur ? f.dataset.voyageurs : f.dataset.moi); met('reste', eur(total - com - (voyageur ? 0 : men)));
    };
    f.addEventListener('input', calcule); f.addEventListener('change', calcule); f.addEventListener('submit', e => e.preventDefault()); calcule();
  });

  /* ---- formulaire : mêmes règles et mêmes messages que sur les autres pages ---- */
  $$('form.form[data-endpoint]').forEach(form => {
    form.noValidate = true;
    const etat = $('[data-form-status]', form), dit = (t, s) => { etat.textContent = t || ''; if (s) etat.dataset.state = s; else delete etat.dataset.state; };
    const champs = [...form.elements].filter(e => e.matches('input, select, textarea') && !/^(hidden|submit|button|reset|image)$/.test(e.type));
    const erreur = e => {
      let p = e.dataset.err && document.getElementById(e.dataset.err);
      if (!p) { p = document.createElement('p'); p.className = 'field__error'; p.id = e.id + '-err'; p.hidden = true; (e.closest('.field') || e.parentElement).append(p); e.dataset.err = p.id; }
      return p;
    };
    const verifie = e => {
      if (e.name === 'botcheck') return true;
      const bon = e.checkValidity(); if (bon && !e.dataset.err) return true;
      const p = erreur(e); p.hidden = bon;
      if (bon) { e.removeAttribute('aria-invalid'); e.removeAttribute('aria-describedby'); return true; }
      e.setAttribute('aria-invalid', 'true'); e.setAttribute('aria-describedby', p.id); p.textContent = e.dataset.error || e.validationMessage; return false;
    };
    champs.forEach(e => e.addEventListener(e.matches('select, [type=checkbox]') ? 'change' : 'input', () => { if (e.getAttribute('aria-invalid') === 'true') verifie(e); }));
    // provenance de la demande, lue dans l'adresse de la page et le site d'origine, sans cookie
    const q = new URLSearchParams(location.search), utm = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].map(k => q.get(k)).filter(Boolean).join(' / ');
    let ref = ''; try { const r = document.referrer && new URL(document.referrer); if (r && r.host !== location.host) ref = r.host; } catch (e) { /* adresse illisible : on s'en passe */ }
    const prov = document.createElement('input'); prov.type = 'hidden'; prov.name = 'provenance'; prov.value = utm || (ref ? 'site : ' + ref : 'direct ou navigation interne'); form.append(prov);
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const faux = champs.filter(e => !verifie(e));
      if (faux.length) { dit(form.dataset.fix.replace('{n}', faux.length), 'err'); faux[0].focus(); return; }
      dit(''); const bouton = $('[type=submit]', form), attente = setTimeout(() => dit(form.dataset.sending), 300);
      bouton.disabled = true; bouton.setAttribute('aria-busy', 'true');
      try {
        const d = new FormData(form); d.delete('redirect'); // « redirect » ne sert qu'à l'envoi sans script
        const r = await fetch(form.dataset.endpoint, { method: 'POST', body: d, headers: { Accept: 'application/json' } });
        if (!r.ok) throw new Error(String(r.status));
        clearTimeout(attente); form.reset(); dit(form.dataset.sent, 'ok');
        document.dispatchEvent(new CustomEvent('lmc:formulaire-envoye'));
        if (form.dataset.thanks) location.assign(form.dataset.thanks);
      } catch (e) { clearTimeout(attente); dit(form.dataset.failed, 'err'); } finally { bouton.disabled = false; bouton.removeAttribute('aria-busy'); }
    });
  });

  /* ---- mesure d'audience sans cookie : seulement si l'outil est présent dans la page ---- */
  const suivi = (nom, n = 0) => {
    if (window.umami && window.umami.track) return window.umami.track(nom);
    if (n < 20 && $('script[data-website-id]')) setTimeout(() => suivi(nom, n + 1), 250);
  };
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href]'); if (!a) return; const h = a.getAttribute('href');
    if (h.startsWith('tel:')) suivi('Appeler'); else if (/wa\.me|whatsapp/i.test(h)) suivi('WhatsApp');
  });
})();
