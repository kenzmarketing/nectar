/* Nectar: your own foods, and reading a nutrition label from a photo.
   "Create a food" opens the food form with saving turned on. A food saved with its serving weight can be measured in grams,
   so it also works in "Build a meal". "Scan a nutrition label" reads a photo of the label on the phone itself
   (the text reader in vendor/ocr/ loads the first time it is used) and fills the same form for you to check. */
(() => {
  if (typeof S === 'undefined' || typeof fillForm !== 'function' || typeof toggleBasket !== 'function' || !document.getElementById('q') || !document.getElementById('f-sg')) return;
  const r2 = x => Math.round(x * 100) / 100;

  /* ---------- saved foods that have a serving weight join the searchable food list ---------- */
  const toO = f => { const k = 100 / f.sg; return { n: f.name, l: String(f.name).toLowerCase(), cal: r2(f.cal * k), p: r2(f.p * k), c: r2(f.c * k), f: r2(f.f * k), fi: r2((f.fi || 0) * k), sl: f.sl || '1 serving', sg: r2(f.sg), common: true, mine: true }; };
  function sync() {
    for (let i = COMMON.length - 1; i >= 0; i--) if (COMMON[i].mine) COMMON.splice(i, 1);
    S.foods.forEach(f => { if (f && f.name && f.sg > 0 && isFinite(f.cal) && !COMMON.some(x => x.l === String(f.name).toLowerCase())) COMMON.push(toO(f)); });
  }

  /* ---------- reading the label text ---------- */
  function parseLabel(text) {
    const lines = String(text || '').replace(/\r/g, '').replace(/[|_]/g, ' ').split('\n').map(s => s.replace(/\s+/g, ' ').trim()).filter(Boolean);
    /* the first amount in a piece of text. "0g" is often read as "Og", and "8g" as "89" */
    const amount = (s, strip9) => {
      const z = s.replace(/\b[Oo](?=\s*m?g\b)/g, '0').replace(/(\d)[Oo]\b/g, '$10');
      const m = /(\d+(?:[.,]\d+)?)\s*(mg|g\b|g(?=\d)|q\b)?/i.exec(z); if (!m) return null;
      let v = parseFloat(m[1].replace(',', '.'));
      if (strip9 && !m[2] && /^\d{2,3}$/.test(m[1]) && m[1].endsWith('9')) v = parseFloat(m[1].slice(0, -1));
      return isFinite(v) ? v : null;
    };
    const after = (re, strip9, skip) => { for (let i = 0; i < lines.length; i++) { const m = re.exec(lines[i]); if (!m || (skip && skip.test(lines[i]))) continue;
      let v = amount(lines[i].slice(m.index + m[0].length), strip9); if (v == null && lines[i + 1] && /^\d{1,4}$/.test(lines[i + 1])) v = parseFloat(lines[i + 1]); if (v != null) return v; } return null; };
    const out = { cal: after(/calories|energy/i, false, /from fat/i), f: after(/total\s*fat|^fat\b/i, true), c: after(/total\s*carb\w*\.?|carbohydrates?/i, true), fi: after(/fib(er|re)/i, true), p: after(/protein/i, true) };
    const sv = lines.find(l => /serving\s*size/i.test(l));
    if (sv) { const t = sv.replace(/^.*serving\s*size:?/i, '').trim().replace(/(\d)\s*9\)/, '$1g)'), g = /(\d+(?:[.,]\d+)?)\s*(g|ml)\b/i.exec(t);
      if (g) out.sg = parseFloat(g[1].replace(',', '.')); const sl = t.replace(/\(?\s*\d+(?:[.,]\d+)?\s*(g|ml)\s*\)?.*$/i, '').replace(/[()]/g, '').trim(); if (sl && sl.length <= 30) out.sl = sl; }
    const got = ['cal', 'p', 'c', 'f'].filter(k => out[k] != null).length; if (got < 2) return null;
    const est = (out.p || 0) * 4 + (out.c || 0) * 4 + (out.f || 0) * 9; if (out.cal == null) out.cal = Math.round(est);
    out.check = got < 4 || (out.cal > 0 && Math.abs(est - out.cal) > Math.max(30, out.cal * 0.35));
    return out;
  }
  let workerP = null;
  function reader() {
    return workerP || (workerP = new Promise((ok, fail) => {
      const base = new URL('vendor/ocr/', location.href).href, s = document.createElement('script'); s.src = base + 'tesseract.min.js';
      s.onload = () => { window.Tesseract.createWorker('eng', 1, { workerPath: base + 'worker.min.js', corePath: base, langPath: base, gzip: true }).then(ok, fail); };
      s.onerror = () => fail(new Error('reader did not load')); document.head.appendChild(s);
    }).catch(e => { workerP = null; throw e; }));
  }
  async function readPhoto(file) {
    const img = await createImageBitmap(file), k = Math.min(1, 2200 / Math.max(img.width, img.height)), cv = document.createElement('canvas');
    cv.width = Math.round(img.width * k); cv.height = Math.round(img.height * k); cv.getContext('2d').drawImage(img, 0, 0, cv.width, cv.height); if (img.close) img.close();
    const w = await reader(), res = await w.recognize(cv); return (res && res.data && res.data.text) || '';
  }

  /* ---------- screen ---------- */
  const css = document.createElement('style');
  css.textContent = '.mfrow{display:grid;grid-template-columns:1fr 1fr;gap:8px}.mfrow .ghost{padding:10px 8px;font-size:14px;min-width:0}'
    + '#mfBusy{position:fixed;inset:0;z-index:55;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:24px;text-align:center;background:rgba(20,12,15,.72);color:#fff;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}#mfBusy[hidden]{display:none}'
    + '#mfBusy b{font-size:19px;font-weight:600}#mfBusy span{font-size:14px;opacity:.85;max-width:280px}#mfBusy i{width:34px;height:34px;border-radius:50%;border:3px solid rgba(255,255,255,.3);border-top-color:#fff;animation:mfspin 1s linear infinite}@keyframes mfspin{to{transform:rotate(360deg)}}';
  document.head.appendChild(css);
  const row = document.createElement('div'); row.className = 'mfrow';
  row.innerHTML = '<button class="ghost" type="button" id="mfLabel">Scan a nutrition label</button><button class="ghost" type="button" id="mfNew">Create a food</button><input id="mfFile" type="file" accept="image/*" capture="environment" hidden>';
  ($('scanBtn') || $('q')).insertAdjacentElement('afterend', row);
  const busy = document.createElement('div'); busy.id = 'mfBusy'; busy.hidden = true; busy.setAttribute('role', 'status');
  busy.innerHTML = '<i aria-hidden="true"></i><b>Reading the label</b><span>This takes a few seconds. The first scan takes longer while the reader loads.</span>';
  document.body.appendChild(busy);

  function openForm(pre, note) {
    if (!S.sheet || !canWrite()) return; S.sheet.mine = true; S.sheet.editId = null;
    fillForm(pre || {}); $('f-save').checked = true;
    const n = $('estNote'); n.textContent = note + (S.sheet.build ? ' Add the serving weight in grams so it can go into this meal.' : ''); n.hidden = false;
    setPane('manual'); if (!(pre && pre.name)) $('f-name').focus();
  }
  $('mfNew').addEventListener('click', () => openForm({}, 'Type the numbers for one serving from the package. The food is saved, so it shows up in search from then on.'));
  $('mfLabel').addEventListener('click', () => { if (S.sheet && canWrite()) $('mfFile').click(); });
  $('mfFile').addEventListener('change', async e => {
    const file = e.target.files[0]; e.target.value = ''; if (!file || !S.sheet) return; busy.hidden = false;
    let lab = null, failed = false;
    try { lab = parseLabel(await Promise.race([readPhoto(file), new Promise((_, no) => setTimeout(() => no(new Error('slow')), 90000))])); } catch (err) { failed = true; }
    busy.hidden = true; if (!S.sheet) return;
    if (!lab) { openForm({}, failed ? 'The label reader did not load. Check your connection and try again, or type the numbers in.' : 'The label could not be read from that photo. Try again with the whole label flat, sharp and well lit, or type the numbers in.'); return; }
    openForm({ qty: 1, cal: lab.cal, p: lab.p ?? '', c: lab.c ?? '', f: lab.f ?? '', fi: lab.fi || '', sg: lab.sg || '', sl: lab.sl || '' },
      'Read from your photo for one serving' + (lab.sg ? ' of ' + lab.sg + ' g' : '') + '. ' + (lab.check ? 'Some numbers look off or are missing, so check each one against the label.' : 'Check each number against the label.') + ' Then give the food a name.');
  });
  $('f-back').addEventListener('click', () => { if (S.sheet) S.sheet.mine = false; });

  /* in Build a meal, a new food goes into the meal's ingredients and the app works out the grams */
  document.addEventListener('submit', e => {
    if (e.target.id !== 'entryForm') return; setTimeout(sync, 50);
    if (!S.sheet || !S.sheet.mine || !S.sheet.build || S.sheet.editId) { if (S.sheet) S.sheet.mine = false; return; }
    e.preventDefault(); e.stopImmediatePropagation(); if (!canWrite()) return;
    const name = $('f-name').value.trim(); if (!name) { $('f-name').focus(); return; }
    const p = num($('f-p').value), c = num($('f-c').value), f = num($('f-f').value), fi = num($('f-fi').value), cal = $('f-cal').value === '' ? Math.round(p * 4 + c * 4 + f * 9) : num($('f-cal').value), sg = num($('f-sg').value);
    if (!(sg > 0)) { const n = $('estNote'); n.textContent = 'Add the serving weight in grams. It is on the label next to the serving size, like 2/3 cup (55 g).'; n.hidden = false; $('f-sg').focus(); return; }
    const food = { name, p, c, f, fi, cal, sg, sl: $('f-sl').value.trim().slice(0, 30) || '1 serving' };
    saveFood(food); let o = COMMON.find(x => x.l === name.toLowerCase()); if (!o) { o = toO(food); COMMON.push(o); }
    S.sheet.mine = false; $('estNote').hidden = true; setPane('search');
    if (S.sheet.basket.some(b => b.o.n === o.n)) toast(name + ' is already in this meal'); else { toggleBasket(o); toast('Added ' + name); }
  }, true);

  sync();
  window.NectarMine = { sync, parseLabel, toO };
})();
