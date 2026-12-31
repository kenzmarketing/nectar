/* Nectar barcode scanner.
   Reads a product barcode with the phone camera, looks the product up in Open Food Facts, and hands it to the app's own
   add flows, so a scanned product behaves like any other food in "One food" and "Build a meal".
   The barcode reader (vendor/barcode-detector.js and vendor/zxing_reader.wasm) loads the first time the scanner opens. */
(() => {
  if (typeof S === 'undefined' || typeof pickFood !== 'function' || typeof toggleBasket !== 'function' || !document.getElementById('q')) return;
  const KEY = 'nectar.scans', MAX = 150, FORMATS = ['ean_13', 'ean_8', 'upc_a', 'upc_e'];
  const OFF = 'https://world.openfoodfacts.org/api/v2/product/';
  const FIELDS = 'code,product_name,product_name_en,generic_name,brands,serving_size,serving_quantity,nutriments';
  const r2 = x => Math.round(x * 100) / 100;

  /* ---------- products scanned before stay searchable on this phone ---------- */
  let saved = [];
  try { const a = JSON.parse(localStorage.getItem(KEY) || '[]'); if (Array.isArray(a)) saved = a.filter(o => o && typeof o.n === 'string' && isFinite(o.cal)); } catch (e) {}
  const known = o => COMMON.some(x => x.l === o.l);
  saved.forEach(o => { o.l = o.n.toLowerCase(); if (!known(o)) COMMON.push(o); });
  function remember(o) {
    saved = [o, ...saved.filter(x => x.code !== o.code)].slice(0, MAX);
    try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {}
    const i = COMMON.findIndex(x => x.code === o.code); if (i >= 0) COMMON.splice(i, 1);
    if (known(o)) { o.n += ' (scanned)'; o.l = o.n.toLowerCase(); }
    COMMON.push(o);
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} }

  /* ---------- label data to the app's food shape (values per 100 g, plus the label's serving) ---------- */
  function toFood(code, p) {
    const n = p.nutriments || {}, v = k => { const x = n[k] === '' || n[k] == null ? NaN : Number(n[k]); return isFinite(x) && x >= 0 ? x : null; };
    const brand = String(p.brands || '').split(',')[0].trim(), pn = String(p.product_name_en || p.product_name || p.generic_name || '').trim();
    const name = ((pn && brand && !pn.toLowerCase().includes(brand.toLowerCase()) ? brand + ' ' + pn : pn || brand) || 'Scanned product').replace(/\s+/g, ' ').slice(0, 80);
    const size = String(p.serving_size || '').trim();
    let sg = Number(p.serving_quantity); if (!isFinite(sg) || sg <= 0) { const m = /([\d.,]+)\s*(g|ml)\b/i.exec(size); sg = m ? parseFloat(m[1].replace(',', '.')) : 0; }
    if (!isFinite(sg) || sg <= 0) sg = 0;
    const per = k => { let x = v(k + '_100g'); if (x == null && sg) { const s = v(k + '_serving'); if (s != null) x = s / sg * 100; } return x; };
    const kcal = get => { let x = get('energy-kcal'); if (x == null) { const kj = get('energy-kj') ?? get('energy'); if (kj != null) x = kj / 4.184; } return x; };
    let cal = kcal(per); const P = per('proteins'), C = per('carbohydrates'), F = per('fat'), FI = per('fiber');
    if (cal == null && P == null && C == null && F == null) {
      /* some labels are stored per serving with no weight for the serving. Those go to the form as one serving. */
      const one = k => v(k + '_serving'), sc = kcal(one), sp = one('proteins'), scb = one('carbohydrates'), sf = one('fat');
      if (sc == null && sp == null && scb == null && sf == null) return { kind: 'bare', name };
      return { kind: 'serving', name, size, form: { name, qty: 1, p: r1(sp || 0), c: r1(scb || 0), f: r1(sf || 0), fi: r1(one('fiber') || 0), cal: r(sc == null ? (sp || 0) * 4 + (scb || 0) * 4 + (sf || 0) * 9 : sc) } };
    }
    if (cal == null) cal = (P || 0) * 4 + (C || 0) * 4 + (F || 0) * 9;
    const o = { n: name, l: name.toLowerCase(), cal: r2(cal), p: r2(P || 0), c: r2(C || 0), f: r2(F || 0), fi: r2(FI || 0), code, scanned: true };
    if (sg) { let sl = size.replace(/\s*\(?\s*[\d.,]+\s*(g|ml)\s*\)?\s*$/i, '').trim().slice(0, 30); if (!sl || /^[\d.,\s]+$/.test(sl)) sl = '1 serving'; o.sl = sl; o.sg = r2(sg); o.common = true; }
    return { kind: 'food', o };
  }
  async function find(code) {
    const hit = saved.find(x => x.code === code); if (hit) { saved = [hit, ...saved.filter(x => x !== hit)]; store(); return { kind: 'food', o: hit }; }
    const ac = new AbortController(), t = setTimeout(() => ac.abort(), 12000);
    try {
      const res = await fetch(OFF + encodeURIComponent(code) + '.json?fields=' + FIELDS, { signal: ac.signal, headers: { Accept: 'application/json' } });
      if (res.status === 404) return { kind: 'none' };
      if (!res.ok) throw new Error('http ' + res.status);
      const j = await res.json(); if (!j || !j.product || j.status === 0) return { kind: 'none' };
      const f = toFood(code, j.product); if (f.kind === 'food') remember(f.o); return f;
    } finally { clearTimeout(t); }
  }

  /* ---------- screen ---------- */
  const css = document.createElement('style');
  css.textContent = '.scanb{display:flex;align-items:center;justify-content:center;gap:9px;width:100%}.scanb svg{flex:none}'
    + '#scan{position:fixed;inset:0;z-index:50;background:#000;color:#fff;display:flex;flex-direction:column;font-family:inherit}#scan[hidden]{display:none}'
    + '#scan video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}'
    + '#scan .sf{position:absolute;left:8%;right:8%;top:24%;height:22%;border:2px solid rgba(255,255,255,.92);border-radius:20px;box-shadow:0 0 0 100vmax rgba(0,0,0,.42);pointer-events:none}'
    + '#scan .st{position:relative;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:calc(16px + env(safe-area-inset-top)) 20px 0}'
    + '#scan .st h2{margin:0;font-size:22px;color:#fff}'
    + '#scan .sx{width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.4);background:rgba(0,0,0,.35);color:#fff;font-size:18px}'
    + '#scan .sb{position:relative;margin-top:auto;display:flex;flex-direction:column;gap:10px;padding:44px 20px calc(18px + env(safe-area-inset-bottom));background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.82) 34%)}'
    + '#scanMsg{margin:0;font-size:16px;font-weight:500;line-height:1.35;text-align:center;min-height:22px}'
    + '#scan .sr{display:flex;gap:8px}#scan .sr input{flex:1;min-width:0;border:0;border-radius:999px;padding:12px 16px;font-size:16px;background:rgba(255,255,255,.96);color:#1b1114;font-family:inherit}'
    + '#scan .sbtn{font:inherit;font-weight:500;font-size:15px;color:#fff;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.38);border-radius:999px;padding:12px 16px;min-height:46px}'
    + '#scan .sbtn:active{transform:scale(.97)}#scan .sbtn:disabled{opacity:.5}'
    + '#scan .sn{margin:0;font-size:11px;opacity:.7;text-align:center}#scanList{display:flex;flex-direction:column;gap:6px}#scanList[hidden]{display:none}';
  document.head.appendChild(css);

  const btn = document.createElement('button');
  btn.type = 'button'; btn.id = 'scanBtn'; btn.className = 'ghost scanb';
  btn.innerHTML = '<svg width="22" height="18" viewBox="0 0 22 18" fill="none" stroke="currentColor" stroke-linecap="round" aria-hidden="true"><path d="M2 2v14M5.5 2v14" stroke-width="2"/><path d="M9 2v14" stroke-width="1.2"/><path d="M12.5 2v14" stroke-width="2.4"/><path d="M16 2v14" stroke-width="1.2"/><path d="M19.5 2v14" stroke-width="2"/></svg>Scan a barcode';
  $('q').insertAdjacentElement('afterend', btn);

  /* ---------- Scanned: the products scanned on this phone, newest first, one tap to use again ---------- */
  const list = document.createElement('div'); list.id = 'scanList'; list.hidden = true; btn.insertAdjacentElement('afterend', list);
  function paint() {
    const show = !!S.sheet && S.sheet.pane === 'search' && !$('q').value.trim() && saved.length > 0; list.hidden = !show; if (!show) { list.innerHTML = ''; return; }
    const B = S.sheet.build ? S.sheet.basket : [];
    list.innerHTML = '<p class="rhead">Scanned</p><ul class="flist">' + saved.slice(0, 15).map((o, i) => { const k = o.sg ? o.sg / 100 : 1;
      return '<li><button class="pick" type="button" data-sc="' + i + '"><span class="t">' + esc(o.n) + (B.some(b => b.o.n === o.n) ? '<span class="tag">added</span>' : '') + '</span><span class="m num">' + esc((o.sg ? o.sl + ', ' : 'per 100 g, ') + macroLine({ cal: o.cal * k, p: o.p * k, c: o.c * k, f: o.f * k })) + '</span></button><button class="rm" type="button" data-scrm="' + i + '" aria-label="Remove ' + esc(o.n) + ' from scanned">&#10005;</button></li>'; }).join('') + '</ul>';
  }
  list.addEventListener('click', e => {
    if (!S.sheet) return; const rm = e.target.closest('[data-scrm]'), pk = e.target.closest('[data-sc]');
    if (rm) { const o = saved[+rm.dataset.scrm]; if (!o) return; saved = saved.filter(x => x !== o); store(); const i = COMMON.indexOf(o); if (i >= 0) COMMON.splice(i, 1); paint(); return; }
    const o = pk && saved[+pk.dataset.sc]; if (!o) return;
    if (S.sheet.build) { toggleBasket(o); return; } /* rows stay put while several are being tapped */
    saved = [o, ...saved.filter(x => x !== o)]; store(); pickFood(o);
  });
  /* the app redraws its results on every change to the search, so the Scanned list follows the same moments */
  if (typeof renderResults === 'function') { const draw = renderResults; renderResults = function () { draw.apply(this, arguments); paint(); }; }

  const box = document.createElement('div');
  box.id = 'scan'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Scan a barcode');
  box.innerHTML = '<video id="scanVid" playsinline muted autoplay></video><div class="sf" aria-hidden="true"></div>'
    + '<div class="st"><h2>Scan a barcode</h2><button class="sx" id="scanX" type="button" aria-label="Close scanner">&#10005;</button></div>'
    + '<div class="sb"><p id="scanMsg" role="status"></p>'
    + '<form class="sr" id="scanForm"><input id="scanNum" type="text" inputmode="numeric" pattern="[0-9 ]*" autocomplete="off" placeholder="Or type the barcode number" aria-label="Barcode number"><button class="sbtn" type="submit">Look up</button></form>'
    + '<button class="sbtn" id="scanPhoto" type="button">Take a photo of the barcode instead</button>'
    + '<input id="scanFile" type="file" accept="image/*" capture="environment" hidden>'
    + '<p class="sn">Product data from Open Food Facts, an open database (ODbL).</p></div>';
  document.body.appendChild(box);
  const vid = $('scanVid'), canvas = document.createElement('canvas'), ctx = canvas.getContext('2d', { willReadFrequently: true });
  const say = t => { $('scanMsg').textContent = t; };
  const READY = 'Hold the barcode inside the frame';
  let on = false, busy = false, stream = null, timer = 0, detP = null, skip = { code: '', until: 0 };

  function detector() {
    return detP || (detP = new Promise((ok, fail) => {
      const s = document.createElement('script'); s.src = 'vendor/barcode-detector.js';
      s.onload = () => { try { const A = window.BarcodeDetectionAPI;
        A.prepareZXingModule({ overrides: { locateFile: (path, prefix) => /\.wasm$/.test(path) ? 'vendor/zxing_reader.wasm' : prefix + path } });
        ok(new A.BarcodeDetector({ formats: FORMATS })); } catch (e) { fail(e); } };
      s.onerror = () => fail(new Error('reader did not load')); document.head.appendChild(s);
    }).catch(e => { detP = null; throw e; }));
  }
  /* draw a frame no larger than 1600 px on its long side and read the barcode from it */
  async function read(src, w, h) {
    const k = Math.min(1, 1600 / Math.max(w, h)); canvas.width = Math.round(w * k); canvas.height = Math.round(h * k);
    ctx.drawImage(src, 0, 0, canvas.width, canvas.height);
    const found = await (await detector()).detect(ctx.getImageData(0, 0, canvas.width, canvas.height));
    const hit = found.map(b => String(b.rawValue || '').replace(/\D/g, '')).find(c => c.length >= 8 && c.length <= 14);
    return hit || '';
  }
  function stopCam() { clearTimeout(timer); if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; } vid.srcObject = null; }
  function close() { on = false; busy = false; stopCam(); box.hidden = true; }
  async function open() {
    if (!S.sheet || on) return;
    on = true; busy = false; box.hidden = false; $('scanNum').value = ''; $('q').blur(); say('Opening the camera');
    detector().catch(() => {});
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say('The camera is not available here. Take a photo of the barcode or type its number.'); return; }
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1920 }, height: { ideal: 1080 } } }); }
    catch (e) { if (on) say(e && (e.name === 'NotAllowedError' || e.name === 'SecurityError') ? 'Camera access is turned off for Nectar. Allow it in your phone settings, or take a photo of the barcode instead.' : 'The camera did not start. Take a photo of the barcode or type its number.'); return; }
    if (!on) { stopCam(); return; }
    vid.srcObject = stream; try { await vid.play(); } catch (e) {}
    say(READY); loop();
  }
  async function loop() {
    clearTimeout(timer); if (!on || !stream) return;
    if (!busy && vid.readyState >= 2 && vid.videoWidth) {
      try { const code = await read(vid, vid.videoWidth, vid.videoHeight);
        if (code && on && !busy && !(code === skip.code && Date.now() < skip.until)) { take(code); return; }
      } catch (e) { if (on) say('The barcode reader did not load. Check your connection, or type the number.'); }
    }
    if (on && stream) timer = setTimeout(loop, 140);
  }
  async function take(code) {
    if (busy) return; busy = true; clearTimeout(timer);
    try { if (navigator.vibrate) navigator.vibrate(40); } catch (e) {}
    say('Found ' + code + '. Looking it up');
    let f; try { f = await find(code); }
    catch (e) { if (!on) return; busy = false; skip = { code, until: Date.now() + 4000 }; say('The product database did not answer. Check your connection and try again.'); if (stream) timer = setTimeout(loop, 1200); return; }
    if (!on) return;
    close(); if (!S.sheet) return;
    const note = $('estNote');
    if (f.kind === 'food') {
      if (S.sheet.build) { if (S.sheet.basket.some(b => b.o.n === f.o.n)) toast(f.o.n + ' is already in this meal'); else { toggleBasket(f.o); toast('Added ' + f.o.n); } }
      else pickFood(f.o);
    } else if (f.kind === 'serving') {
      fillForm(f.form); note.textContent = 'These are the label numbers for one serving' + (f.size ? ' (' + f.size + ')' : '') + '. Change the servings to match what you ate.'; note.hidden = false; setPane('manual');
    } else {
      fillForm({ name: f.kind === 'bare' ? f.name : '' }); $('f-save').checked = true;
      note.textContent = (f.kind === 'bare' ? 'This product is listed without its nutrition facts.' : 'That barcode is not in the product database yet.') + ' Type the numbers from the label once. It is saved, so it shows up in search from then on.'; note.hidden = false;
      setPane('manual'); $('f-name').focus();
    }
  }

  btn.addEventListener('click', open);
  $('scanX').addEventListener('click', close);
  $('scanForm').addEventListener('submit', e => { e.preventDefault(); const code = $('scanNum').value.replace(/\D/g, ''); if (code.length < 8 || code.length > 14) { say('A barcode number has 8 to 14 digits. It is printed under the bars.'); return; } $('scanNum').blur(); take(code); });
  $('scanPhoto').addEventListener('click', () => $('scanFile').click());
  $('scanFile').addEventListener('change', async e => {
    const file = e.target.files[0]; e.target.value = ''; if (!file || !on || busy) return; say('Reading the photo');
    try { const img = await createImageBitmap(file), code = await read(img, img.width, img.height); if (img.close) img.close();
      if (!on) return; if (code) take(code); else say('No barcode found in that photo. Fill the frame with the barcode and try again.');
    } catch (err) { if (on) say('That photo could not be read. Try again or type the number.'); }
  });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState !== 'visible' && on) close(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && on) close(); });
  $('closeSheet').addEventListener('click', close);
  window.NectarScan = { toFood, take, open, close };
})();
