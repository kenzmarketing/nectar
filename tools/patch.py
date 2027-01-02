import sys, re
src, out = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()
def sub(old, new, count=1):
    global h
    assert h.count(old) >= 1, 'missing: ' + old[:70]
    if count == 1: assert h.count(old) == 1, 'not unique: ' + old[:70]
    h = h.replace(old, new)

# ---- head: installable app tags ----
h = re.sub(r'<meta name="claude:search"[^>]*>\n', '', h)
m = re.search(r'<meta name="viewport" content="([^"]*)">', h)
assert m, 'missing viewport tag'
vp = m.group(1) if 'viewport-fit' in m.group(1) else m.group(1) + ', viewport-fit=cover'
h = h.replace(m.group(0), '<meta name="viewport" content="' + vp + '">\n'
    '<meta name="description" content="Nectar, a food diary with meal plans timed around your day.">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<meta name="theme-color" content="#D0654F">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<meta name="apple-mobile-web-app-title" content="Nectar">\n'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n'
    '<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">', 1)

# ---- the top of the screen is an extension of the app's background ----
# The phone tints the strip behind the clock from the page's own background color, so that color follows the sky (see tintTop in the storage block).
sub('</head>', '<style>\nbody{padding-top:env(safe-area-inset-top)}\n.mtime{position:relative;display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--ink);font-weight:600;cursor:pointer}\n.mtime::after{content:"\\25BE";font-size:11px;color:var(--muted)}\n.mtime input{position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;border:0;opacity:0;font-size:16px;cursor:pointer}\n.mtreset{border:0;background:none;padding:6px 4px;font:inherit;font-weight:500;color:inherit;text-decoration:underline;cursor:pointer}\n</style>\n</head>')

# ---- safe area for the floating nav and toast ----
sub('nav.tabbar{position:fixed;left:0;right:0;bottom:14px;', 'nav.tabbar{position:fixed;left:0;right:0;bottom:calc(14px + env(safe-area-inset-bottom));')
sub('#toast{position:fixed;left:16px;right:16px;bottom:104px;', '#toast{position:fixed;left:16px;right:16px;bottom:calc(104px + env(safe-area-inset-bottom));')

# ---- account card on the Plan tab ----
account = '''<section data-pg="backup" data-pt="Account and backup" class="card" id="acctCard">
    <h2>Your account</h2>
    <p class="note muted" id="acctLine" style="margin-top:6px"></p>
    <div class="row2" style="gap:10px;margin-top:14px;flex-wrap:wrap">
      <button class="ghost" id="acctExport" type="button">Save a backup</button>
      <button class="ghost" id="acctImport" type="button">Restore a backup</button>
      <button class="ghost danger" id="acctOut" type="button">Sign out</button>
    </div>
    <input id="acctFile" type="file" accept="application/json,.json" hidden>
    <p class="note muted">A backup is a file with your whole log, foods and plan. Restoring one adds it to this account.</p>
  </section>
  '''
if '<button class="ghost" id="redoIntro"' in h:
    sub('<button class="ghost" id="redoIntro"', account + '<button class="ghost" id="redoIntro"')
else:
    sub('<section class="card explain">', account + '<section class="card explain">')

# ---- sign-in screen ----
auth = '''<style>
#auth{position:fixed;inset:0;z-index:60;overflow-y:auto;display:flex;align-items:center;justify-content:center;padding:calc(24px + env(safe-area-inset-top)) 20px calc(24px + env(safe-area-inset-bottom));color:#fff;background:#D0654F;isolation:isolate}
#auth[hidden]{display:none}
#auth .ab{position:absolute;inset:-20%;z-index:-1;filter:blur(60px)}
#auth .ab i{position:absolute;border-radius:50%}
#auth .ab i:nth-child(1){width:70%;height:55%;left:-10%;top:-6%;background:#D0654F}
#auth .ab i:nth-child(2){width:65%;height:50%;right:-12%;top:14%;background:#D98A9E}
#auth .ab i:nth-child(3){width:70%;height:50%;left:4%;bottom:-4%;background:#E8B48C}
#auth .ab i:nth-child(4){width:52%;height:44%;right:-6%;bottom:4%;background:#B9A0CF}
#auth form{width:100%;max-width:380px;display:flex;flex-direction:column;gap:12px}
#auth h1{font:italic 400 64px/1 var(--display);text-align:center;margin:0}
#auth .tag{border:0;color:#fff;text-align:center;font-size:16px;font-weight:500;margin:0 0 14px;padding:0;white-space:normal}
#auth label{display:flex;flex-direction:column;gap:5px;font-size:13px;font-weight:600}
#auth input{border:1px solid rgba(255,255,255,.55);background:rgba(255,255,255,.92);color:#2A1720;border-radius:14px;padding:13px 14px;font-size:16px;width:100%}
#auth .go{border:0;border-radius:999px;background:#2A1720;color:#fff;font-weight:700;min-height:50px;margin-top:6px}
#auth .go:disabled{opacity:.6}
#auth .alt{border:0;background:none;color:#fff;font-weight:600;text-decoration:underline;padding:10px;font-size:15px}
#auth .msg{min-height:20px;font-size:14px;font-weight:600;text-align:center;margin:0}
</style>
<div id="auth" role="dialog" aria-modal="true" aria-label="Sign in" hidden>
  <div class="ab" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
  <form id="authForm" autocomplete="on">
    <h1>Nectar</h1>
    <p class="tag" id="authTag">Sign in to open your log.</p>
    <label>Email<input id="au-email" type="email" inputmode="email" autocomplete="username" autocapitalize="off" required></label>
    <label>Password<input id="au-pass" type="password" autocomplete="current-password" minlength="6" required></label>
    <p class="msg" id="authMsg" role="status"></p>
    <button class="go" id="authGo" type="submit">Sign in</button>
    <button class="alt" id="authAlt" type="button">New here? Create an account</button>
  </form>
</div>
'''
sub('<div id="veil"></div>', auth + '<div id="veil"></div>')

# ---- status line wording for the standalone app ----
sub("st.textContent = 'This view cannot save. Entries here last until you close the page.';",
    "st.textContent = 'You are offline, so changes will not be saved. They will load again when you reconnect.';")

# ---- the setup intro waits for a real load ----
sub("if (S.introChecked || !S.loaded || (S.mode === 'cloud' && !S.setLoaded)) return;", "if (S.introChecked || !S.loaded || !S.setLoaded) return;")

# ---- supabase client before the app script ----
sub('<script>\nconst $ = id =>', '<script src="vendor/supabase.js"></script>\n<script>\nconst $ = id =>')

# ---- storage layer ----
a = h.index('/* ---------- storage ---------- */')
b = h.index('/* ---------- boot, and keep in-progress input across page updates ---------- */')
storage = r'''/* ---------- storage: each person's log lives in their own rows of one Supabase table ---------- */
const SB_URL = 'https://hyrpocdltzvartzlvudd.supabase.co';
const SB_KEY = 'sb_publishable_M87ZQltYV-XaT6AEuvAcDw_bs-NVr_h';
const sb = window.supabase && window.supabase.createClient ? window.supabase.createClient(SB_URL, SB_KEY) : null;
let uidNow = null, userEmail = '', pendingWrites = 0, writeSeq = 0, pulling = false, authNew = false;
async function sbWrite(fn) { pendingWrites++; writeSeq++; try { const { error } = await fn(); if (error) throw error; } finally { pendingWrites--; } }
const putDoc = (col, id, data) => sbWrite(() => sb.from('docs').upsert({ user_id: uidNow, col, id, data, updated_at: new Date().toISOString() }));
const dropDoc = (col, id) => sbWrite(() => sb.from('docs').delete().eq('col', col).eq('id', id));
const sortFoods = () => { S.foods.sort((x, y) => String(x.name).localeCompare(String(y.name))); if (window.NectarMine) window.NectarMine.sync(); if (S.sheet && S.sheet.pane === 'search') renderResults(); };
function applyDocs(rows) {
  const days = {}, weights = {}, wo = {}, wk = {}, mt = {}, locks = {}, breath = {}, foods = []; let set = null;
  rows.forEach(row => { const x = row.data || {};
    if (row.col === 'settings') set = x;
    else if (row.col === 'foods') { if (x.name) foods.push({ ...x, _id: row.id }); }
    else if (row.col === 'days') { days[row.id] = Array.isArray(x.items) ? x.items.map(i => ({ ...i })) : []; if (typeof x.weight === 'number') weights[row.id] = x.weight; if (typeof x.wo === 'string') wo[row.id] = x.wo; if (typeof x.wk === 'string') wk[row.id] = x.wk; if (x.mt && typeof x.mt === 'object') mt[row.id] = { ...x.mt }; if (typeof x.br === 'number') breath[row.id] = x.br; if (x.locks && typeof x.locks === 'object') locks[row.id] = JSON.parse(JSON.stringify(x.locks)); } });
  if (set) { S.targets = { cal: num(set.cal) || DEF.cal, p: num(set.p), c: num(set.c), f: num(set.f), fi: num(set.fi) || DEF.fi }; S.plan = planFrom(set.plan || {}); }
  S.days = days; S.weights = weights; S.wo = wo; S.wk = wk; S.mt = mt; S.locks = locks; S.breath = breath; S.foods = foods; sortFoods();
}
async function pull() {
  if (pulling || !uidNow) return false; pulling = true; const seq = writeSeq;
  try {
    const [d, o] = await Promise.all([sb.from('docs').select('col,id,data').eq('col', 'days').gte('id', CUTOFF).limit(1000), sb.from('docs').select('col,id,data').neq('col', 'days').limit(1000)]);
    if (d.error || o.error) throw (d.error || o.error);
    if (pendingWrites || seq !== writeSeq) return true;
    applyDocs([...d.data, ...o.data]); return true;
  } catch (e) { return false; } finally { pulling = false; }
}
function showAuth(on) { $('auth').hidden = !on; document.body.style.overflow = on ? 'hidden' : ''; if (on) { $('authMsg').textContent = ''; setTimeout(() => $('au-email').focus(), 50); } }
function authMode(isNew) { authNew = isNew; $('authGo').textContent = isNew ? 'Create account' : 'Sign in'; $('authAlt').textContent = isNew ? 'Have an account? Sign in' : 'New here? Create an account'; $('authTag').textContent = isNew ? 'Create your account to start your log.' : 'Sign in to open your log.'; $('au-pass').autocomplete = isNew ? 'new-password' : 'current-password'; $('authMsg').textContent = ''; }
$('authAlt').addEventListener('click', () => authMode(!authNew));
$('authForm').addEventListener('submit', async e => {
  e.preventDefault(); if (!sb) return; const email = $('au-email').value.trim(), password = $('au-pass').value, go = $('authGo'), msg = $('authMsg');
  go.disabled = true; msg.textContent = authNew ? 'Creating your account' : 'Signing in';
  try {
    const res = authNew ? await sb.auth.signUp({ email, password }) : await sb.auth.signInWithPassword({ email, password });
    if (res.error) { const m = String(res.error.message || '');
      msg.textContent = /invalid login/i.test(m) ? 'That email and password do not match.' : /already registered/i.test(m) ? 'That email already has an account. Sign in instead.' : /at least/i.test(m) ? 'Use a password with at least 6 characters.' : /fetch|network/i.test(m) ? 'No connection. Check your internet and try again.' : m || 'That did not work. Try again.'; }
    else if (!res.data.session) msg.textContent = 'Check your email to confirm your account, then sign in.';
    else { $('au-pass').value = ''; msg.textContent = ''; await connect(); }
  } catch (err) { msg.textContent = 'No connection. Check your internet and try again.'; }
  go.disabled = false;
});
async function connect() {
  if (!sb) { S.mode = 'local'; S.loaded = true; render(); return; }
  let session = null; try { session = (await sb.auth.getSession()).data.session; } catch (e) {}
  if (!session) { uidNow = null; showAuth(true); return; }
  uidNow = session.user.id; userEmail = session.user.email || ''; showAuth(false);
  $('acctLine').textContent = 'Signed in as ' + userEmail + '. Your log is private to this account.';
  S.mode = 'cloud'; S.loaded = false; S.slow = false; render();
  settingsRef = { set: data => putDoc('settings', 'main', data) };
  daysCol = { doc: id => ({ set: data => putDoc('days', id, data) }) };
  foodsCol = { add: data => { const id = newId(); S.foods.push({ ...data, _id: id }); sortFoods(); return putDoc('foods', id, data); },
    doc: id => ({ delete: () => { S.foods = S.foods.filter(x => x._id !== id); sortFoods(); return dropDoc('foods', id); } }) };
  const ok = await pull();
  if (!ok) { S.mode = 'local'; S.loaded = true; render(); return; }
  S.loaded = true; S.setLoaded = true; render(); setTimeout(maybeIntro, 0);
}
async function refresh() { if (!sb || !uidNow || pendingWrites) return; if (S.mode === 'local') { connect(); return; } if (await pull()) render(); }
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') refresh(); });
addEventListener('online', refresh);
$('acctOut').addEventListener('click', async () => { if (!sb) return; try { await sb.auth.signOut(); } catch (e) {} location.reload(); });
$('acctExport').addEventListener('click', async () => {
  if (!sb || !uidNow) return; const { data, error } = await sb.from('docs').select('col,id,data').limit(5000); if (error) { toast('The backup could not be made. Check your connection.', true); return; }
  const url = URL.createObjectURL(new Blob([JSON.stringify({ app: 'nectar', v: 1, saved: new Date().toISOString(), docs: data })], { type: 'application/json' })), a = document.createElement('a');
  a.href = url; a.download = 'nectar-backup-' + TODAY + '.json'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 2000); toast('Backup saved');
});
$('acctImport').addEventListener('click', () => $('acctFile').click());
$('acctFile').addEventListener('change', async e => {
  const file = e.target.files[0]; e.target.value = ''; if (!file || !sb || !uidNow) return;
  try { const j = JSON.parse(await file.text()); if (!j || j.app !== 'nectar' || !Array.isArray(j.docs)) throw 0;
    const rows = j.docs.filter(x => x && ['days', 'foods', 'settings'].includes(x.col) && typeof x.id === 'string' && x.data && typeof x.data === 'object').map(x => ({ user_id: uidNow, col: x.col, id: x.id, data: x.data, updated_at: new Date().toISOString() }));
    if (!rows.length) throw 0;
    for (let i = 0; i < rows.length; i += 200) { const { error } = await sb.from('docs').upsert(rows.slice(i, i + 200)); if (error) throw error; }
    await pull(); render(); toast('Backup restored, ' + rows.filter(x => x.col === 'days').length + ' days loaded');
  } catch (err) { toast('That file could not be restored.', true); }
});
async function connectSample() { sample = null; }
/* a meal's time can be changed for one day from that meal's page. Saved when the time picker closes, so the page is not redrawn under an open picker. */
function setMealTime(k, id, v) { const o = { ...(S.mt[k] || {}) }; if (tmin(v) == null) delete o[id]; else o[id] = v; if (Object.keys(o).length) S.mt[k] = o; else delete S.mt[k]; render(); if (S.mp) renderMealPg(); writeDay(k); }
$('mealPg').addEventListener('focusout', e => { const i = e.target.closest && e.target.closest('[data-mtime]'); if (!i || !canWrite() || tmin(i.value) == null || i.value === dayTimes(S.sel).times[i.dataset.mtime]) return; setMealTime(S.sel, i.dataset.mtime, i.value); });
$('mealPg').addEventListener('click', e => { const b = e.target.closest('[data-mtreset]'); if (b && canWrite()) setMealTime(S.sel, b.dataset.mtreset, ''); });
/* keep the strip behind the phone's clock the same color as the top of the sky, whatever the phase, palette or brightness */
function tintTop() { const sky = document.querySelector('.sky'); if (!sky) return; const c = getComputedStyle(sky).backgroundColor; if (!c || c === 'rgba(0, 0, 0, 0)' || c === tintTop.last) return; tintTop.last = c;
  document.body.style.backgroundColor = c; /* body only. Giving the page root its own color would make the body paint a flat layer over the sky. */ const m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute('content', c); }
(() => { const sky = document.querySelector('.sky'), again = () => { tintTop(); setTimeout(tintTop, 900); setTimeout(tintTop, 1900); };
  again(); if (sky && window.MutationObserver) { const mo = new MutationObserver(again); mo.observe(sky, { attributes: true }); mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-pal', 'class'] }); }
  try { matchMedia('(prefers-color-scheme:dark)').addEventListener('change', again); } catch (e) {} })();
if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));

'''
h = h[:a] + storage + h[b:]

# ---- add-food sheet: room between the picked ingredients, the button and the notes ----
sub('.basket{display:flex;flex-wrap:wrap;gap:6px}', '#results{display:flex;flex-direction:column;gap:12px}\n.basket{display:flex;flex-wrap:wrap;gap:8px}')

# ---- meal builder totals: one bar per number, with how much is left ----
sub('<div class="preview num" id="b-totals"></div>', '<div class="btot num" id="b-totals"></div>')
sub("""  $('b-totals').innerHTML = [['cal', 'Calories', ''], ['p', 'Protein', ' g'], ['c', 'Carbs', ' g'], ['f', 'Fat', ' g']].map(x => '<div><b>' + r(tt[x[0]]) + '</b><span>' + x[1] + '<br>of ' + r(t[x[0]]) + x[2] + '</span></div>').join('');""",
    """  $('b-totals').innerHTML = [['cal', 'Calories', ' cal', 'accent'], ['p', 'Protein', ' g', 'protein'], ['c', 'Carbs', ' g', 'carbs'], ['f', 'Fat', ' g', 'fat']].map(x => { const have = e5(tt[x[0]], t[x[0]], x[0] === 'cal'), goal = r(t[x[0]]), left = goal - have, pct = goal ? Math.min(100, have / goal * 100) : have ? 100 : 0;
    return '<div class="bt' + (left < 0 ? ' over' : left === 0 && goal ? ' hit' : '') + '"><div class="bth"><span class="btn">' + x[1] + '<small>' + have + ' of ' + goal + (x[0] === 'cal' ? '' : x[2]) + '</small></span><span class="btv">' + (left > 0 ? '<b>' + left + x[2] + '</b> left' : left < 0 ? '<b>' + -left + x[2] + '</b> over' : '<b>On target</b>') + '</span></div><div class="btbar" role="img" aria-label="' + x[1] + ', ' + have + ' of ' + goal + '"><i style="width:' + pct.toFixed(0) + '%;background:var(--' + x[3] + ')"></i></div></div>'; }).join('');""")
sub('.preview b{display:block;font:600 22px var(--body)}', '.preview b{display:block;font:600 22px var(--body)}\n'
    '.btot{background:var(--bg);border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:14px}\n'
    '.bt .bth{display:flex;justify-content:space-between;align-items:baseline;gap:10px}\n'
    '.bt .btn{font-size:15px;font-weight:600}.bt .btn small{font-size:12px;font-weight:400;color:var(--muted);margin-left:7px}\n'
    '.bt .btv{font-size:13px;color:var(--muted);white-space:nowrap}.bt .btv b{font:600 17px var(--body);color:var(--ink)}\n'
    '.bt .btbar{height:12px;border-radius:999px;background:color-mix(in srgb,var(--ink) 10%,transparent);overflow:hidden;margin-top:7px}\n'
    '.bt .btbar i{display:block;height:100%;min-width:0;border-radius:999px}\n'
    '.bt.over .btbar i{background:var(--over)!important}.bt.over .btv,.bt.over .btv b{color:var(--over)}.bt.hit .btv b{color:var(--gold)}')

# ---- Build it opens straight on the ingredient search. The empty builder screen only repeated the meal page. ----
sub("setPane('build'); $('sheetTitle').textContent = 'Build ' + mealName(meal); }", "setPane(S.sheet.basket.length ? 'build' : 'search'); $('sheetTitle').textContent = 'Build ' + mealName(meal); }")

# ---- a long food name must not push a Today meal card wider than the screen ----
sub('.mrow{display:grid;grid-template-columns:48px 1fr;gap:8px;align-items:start}', '.mrow{display:grid;grid-template-columns:48px minmax(0,1fr);gap:8px;align-items:start}\n.mrow>.meal{min-width:0}')

# ---- clean numbers: daily targets and every meal's plan are multiples of 5 (calories follow, since 4P + 4C + 9F of clean macros is clean) ----
sub('const r1 = n => Math.round(n * 10) / 10;', 'const r1 = n => Math.round(n * 10) / 10;\nconst r5 = n => Math.round((+n || 0) / 5) * 5;\nconst T5 = t => ({ ...t, cal: r5(t.cal), p: r5(t.p), c: r5(t.c), f: r5(t.f), fi: r5(t.fi) });\n/* eaten totals show as multiples of 5 too. Nearest 5, or up to the next 5 once the total is past its target (the same margins the app already calls over). */\nconst e5 = (v, goal, cal) => goal != null && v - goal > (cal ? 10 : 2) ? Math.ceil(v / 5 - 1e-9) * 5 : r5(v);\nconst eat5 = (t, g) => ({ ...t, cal: e5(t.cal, g && g.cal, true), p: e5(t.p, g && g.p), c: e5(t.c, g && g.c), f: e5(t.f, g && g.f), fi: r5(t.fi) });')
h, n5 = re.subn(r'S\.targets = ([^;\n]+);', r'S.targets = T5(\1);', h)
assert n5 == 5, 'expected 5 places that set the daily targets, found %d' % n5
sub("""  const split = (total, w, ids) => { const sw = ids.reduce((a, id) => a + w[id], 0), out = {}; let used = 0;
    ids.forEach((id, i) => { const v = Math.max(0, i === ids.length - 1 ? r(total - used) : r(total * w[id] / sw)); out[id] = v; used += v; }); return out; };""",
    """  /* what is left for the day rounds up to the next 5, then the meals share it in steps of 5, largest leftover first, so every planned number is a multiple of 5 */
  const split = (total, w, ids) => { const sw = ids.reduce((a, id) => a + w[id], 0), out = {}, U = Math.ceil(Math.max(0, total) / 5 - 1e-9), raw = ids.map(id => sw ? U * w[id] / sw : 0), fl = raw.map(x => Math.floor(x + 1e-9)); let left = U - fl.reduce((a, b) => a + b, 0);
    raw.map((x, i) => [x - fl[i], i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).forEach(([, i]) => { if (left > 0) { fl[i]++; left--; } }); ids.forEach((id, i) => { out[id] = fl[i] * 5; }); return out; };""")
sub('fl = Math.min(FLOOR, Math.floor(total / n)), extra', 'fl = Math.min(FLOOR, Math.floor(total / n / 5 + 1e-9) * 5), extra')

# ---- the totals shown for a day and for each meal use the clean eaten numbers. Each food keeps its exact label numbers. ----
sub('items = itemsOf(S.sel), s = sum(items), ok = canWrite();', 'items = itemsOf(S.sel), s = eat5(sum(items), T), ok = canWrite();')
sub('ms = sum(list), pl = P.meals[id].plan;', 'pl = P.meals[id].plan, ms = eat5(sum(list), pl);')
sub('ms = sum(list), pl = M.plan, lkd = M.locked,', 'pl = M.plan, ms = eat5(sum(list), pl), lkd = M.locked,')
sub("const pl = planFor(S.sel).meals[S.sheet.meal].plan, e = sum(itemsOf(S.sel).filter(it => it.meal === S.sheet.meal));", "const pl = planFor(S.sel).meals[S.sheet.meal].plan, e = eat5(sum(itemsOf(S.sel).filter(it => it.meal === S.sheet.meal)), pl);")

# ---- label rounding: a meal is not called over when its label calories are within 5% of plan and protein, carbs and fat all show on target ----
# Food labels round calories per serving, so a meal can match all three macros and still add up a few calories high. The logged numbers do not change.
sub('const eat5 = (t, g) =>', "const near = (raw, pl) => raw.cal - pl.cal <= Math.max(10, pl.cal * 0.05) && ['p', 'c', 'f'].every(m => e5(raw[m], pl[m]) === r5(pl[m]));\nconst eat5 = (t, g) =>")
sub("left = goal - have, pct =", "left = goal - have, ok5 = x[0] === 'cal' && left < 0 && near(tt, t), pct =")
sub("(left < 0 ? ' over' : left === 0 && goal ? ' hit' : '')", "(left < 0 && !ok5 ? ' over' : (left === 0 && goal) || ok5 ? ' hit' : '')")
sub("left < 0 ? '<b>' + -left + x[2] + '</b> over' : '<b>On target</b>')", "left < 0 && !ok5 ? '<b>' + -left + x[2] + '</b> over' : '<b>On target</b>')")
sub("dc = ms.cal - pl.cal, over = has && dc > 10;", "dc = ms.cal - pl.cal, over = has && dc > 10 && !near(sum(list), pl);")
sub("const d = sum(itemsOf(S.sel).filter(x => x.meal === meal)).cal - m.plan.cal; if (d > 10) toast(", "const raw = sum(itemsOf(S.sel).filter(x => x.meal === meal)), d = raw.cal - m.plan.cal; if (d > 10 && !near(raw, m.plan)) toast(")
sub("after = sum(itemsOf(S.sel).filter(it => it.meal === S.sheet.meal)).cal + t.cal - pl.cal, on = $('a-over')", "cur = sum(itemsOf(S.sel).filter(it => it.meal === S.sheet.meal)), after0 = cur.cal + t.cal - pl.cal, after = after0 > 10 && near({ cal: cur.cal + t.cal, p: cur.p + t.p, c: cur.c + t.c, f: cur.f + t.f }, pl) ? 10 : after0, on = $('a-over')")

# ---- a meal's time can be changed for that day from the meal's page ----
sub("wo: {}, wk: {}, locks: {},", "wo: {}, wk: {}, mt: {}, locks: {},")
sub("if (S.wk[k]) doc.wk = S.wk[k];", "if (S.wk[k]) doc.wk = S.wk[k]; if (S.mt[k] && Object.keys(S.mt[k]).length) doc.mt = S.mt[k];")
sub("function dayTimes(k) {", "function dayTimes(k) { const d = dayTimes0(k), o = S.mt[k]; if (!o) return d; const times = { ...d.times }; let any = false; Object.keys(o).forEach(id => { if (times[id] !== undefined && tmin(o[id]) != null) { times[id] = o[id]; any = true; } }); return any ? { ...d, times } : d; }\nfunction dayTimes0(k) {")
sub("""<p class="mpsub num">' + clock(dayTimes(S.sel).times[id]) + (id === P.pre""",
    """<p class="mpsub num">' + (ok ? '<label class="mtime">' + clock(dayTimes(S.sel).times[id]) + '<input type="time" data-mtime="' + id + '" value="' + dayTimes(S.sel).times[id] + '" aria-label="Time for this meal"></label>' + ((S.mt[S.sel] || {})[id] ? ' <button type="button" class="mtreset" data-mtreset="' + id + '">Reset</button>' : '') : clock(dayTimes(S.sel).times[id])) + (id === P.pre""")

# ---- the meal page uses the same 5% label-rounding margin as the cards and the builder ----
sub("const over = has && ms[k] - pl[k] > (k === 'cal' ? 10 : 2), pct =", "const over = has && ms[k] - pl[k] > (k === 'cal' ? 10 : 2) && !(k === 'cal' && near(sum(list), pl)), pct =")
sub("dc > 10 ? 'Over this meal\\'s plan by '", "dc > 10 && !near(sum(list), pl) ? 'Over this meal\\'s plan by '")

# ---- barcode scanner (scan.js, with the reader in vendor/) ----
sub('</body>', '<script src="scan.js"></script>\n</body>')

# ---- the streak counts a day only when every meal of that day has food logged (all 4, or all 5 on a five meal plan) ----
sub("function streak() { let k = itemsOf(TODAY).length ? TODAY : shift(TODAY, -1), n = 0; while (k >= CUTOFF && itemsOf(k).length) { n++; k = shift(k, -1); } return n; }",
    "const fullDay = k => { const its = itemsOf(k); return ALLMEALS.every(id => (id === 'meal5' && S.plan.nmeals !== 5 && !its.some(it => it.meal === 'meal5')) || its.some(it => it.meal === id)); };\nfunction streak() { let k = fullDay(TODAY) ? TODAY : shift(TODAY, -1), n = 0; while (k >= CUTOFF && fullDay(k)) { n++; k = shift(k, -1); } return n; }")

# ---- protein is recommended from the goal, the activity level and the life stage, and rises in the luteal phase ----
# Grams per kg of goal weight when losing, of current weight otherwise. Rows are activity: mostly sitting, light, moderate, very active.
# Sedentary and lightly active women sit in the 1.2 to 1.6 range that bone and aging groups advise (ESCEO, PROT-AGE).
# Women who train sit in the 1.4 to 2.2 range of the ISSN female athlete position stand (2023), which puts peri and postmenopausal
# women who train at the upper end, and suggests about 12% more in the luteal phase.
sub("function intake(cur, goal, date, me, aim, def) {",
    """const stageNow = () => { const el = document.getElementById('intro'); return el && !el.hidden && typeof IN !== 'undefined' && IN.stage ? (IN.stage === 'cycle' ? '' : IN.stage) : (S.plan.meno || ''); };
function proteinPerKg(aim, act, stage) { const row = stage === 'post' ? [1.2, 1.4, 1.8, 2.0] : stage === 'peri' ? [1.2, 1.4, 1.7, 1.9] : [1.2, 1.4, 1.6, 1.8], i = act >= 1.7 ? 3 : act >= 1.5 ? 2 : act >= 1.3 ? 1 : 0;
  return Math.min(2.2, Math.round((row[i] + (aim === 'recomp' ? 0.3 : aim === 'lose' || aim === 'gain' ? 0.2 : 0)) * 10) / 10); }
function proteinWhy(x) { const st = x.stage, hard = x.act >= 1.5;
  return 'Protein is ' + x.ppk.toFixed(1) + ' g per kg of your ' + (x.aim === 'lose' ? 'goal' : 'current') + ' weight, about ' + (x.ppk / 2.2046).toFixed(2) + ' g per lb. It is set from your goal, how much you train' + (st ? ' and your life stage' : '') + '. '
    + (st && hard ? 'In ' + (st === 'post' ? 'menopause' : 'perimenopause') + ' muscle responds less to training and protein, so women who train are set toward the top of the range.' : st ? 'With lighter training, this sits in the range advised for muscle and bone in ' + (st === 'post' ? 'menopause' : 'perimenopause') + '. It goes up if you set a higher activity level.' : hard ? 'More training and a deficit both raise the amount that protects muscle.' : 'It goes up if you set a higher activity level.'); }
function intake(cur, goal, date, me, aim, def) {""")
sub("const p = r5(pg), f = Math.max(40, r5(fg)),", "const stage = stageNow(), ppk = proteinPerKg(aim, me.act, stage), p = r5((aim === 'lose' ? Math.min(cur, goal) : cur) / 2.2046 * ppk), f = Math.max(40, r5(fg)),")
sub("return { aim, tdee, cal: total,", "return { aim, ppk, stage, act: me.act, tdee, cal: total,")
sub("' g, fiber ' + x.fi + ' g</p>'", "' g, fiber ' + x.fi + ' g</p>' + '<p class=\"note muted\">' + proteinWhy(x) + '</p>'")
sub("with 1 g of protein per pound of goal weight to protect muscle while you lose.", "with protein set to protect muscle while you lose.")
sub("with 1 g of protein per pound, which supports muscle gain while limiting fat.", "with protein set to support muscle gain while limiting fat.")
sub("ph && ph.name === 'luteal' ? { ...T, c: T.c + 25, cal: T.cal + 100 } : T;", "ph && ph.name === 'luteal' ? { ...T, p: T.p + lutP(T), c: T.c + 25, cal: T.cal + 100 + lutP(T) * 4 } : T;")
sub("function targetsFor(k) {", "const lutP = T => Math.round(T.p * 0.12 / 5) * 5;\nfunction targetsFor(k) {")
sub("Add 100 calories of carbs during the luteal phase", "In the luteal phase, add 100 calories of carbs and about 12% more protein")
h = h.replace("' Your target already includes 100 extra calories of carbs today.'", "' Your target already includes 100 extra calories of carbs and extra protein today.'").replace("' You can turn on 100 extra calories of carbs for this phase on the Plan tab.'", "' You can turn on extra carbs and protein for this phase on the Plan tab.'")

# ---- your own foods and nutrition label scanning (myfoods.js, with the text reader in vendor/ocr/) ----
sub("""      <label class="check" id="saveRow">""",
    """      <div id="sgRow">
        <div class="grid2" style="grid-template-columns:1fr 1fr">
          <label class="f">Serving size<input id="f-sl" type="text" autocomplete="off" maxlength="30" placeholder="Like 2/3 cup"></label>
          <label class="f">Serving weight (g)<input id="f-sg" type="number" inputmode="decimal" min="0" step="any" placeholder="Optional"></label>
        </div>
        <p class="note muted" style="margin:8px 0 0">With a serving weight, a saved food can be measured in grams and used in Build a meal.</p>
      </div>
      <label class="check" id="saveRow">""")
sub("S.est = !!f.est; $('f-save').checked = false;", "S.est = !!f.est; $('f-save').checked = false; $('f-sg').value = f.sg || ''; $('f-sl').value = f.sl || '';")
sub("$('saveRow').style.display = editing ? 'none' : 'flex';", "$('saveRow').style.display = editing ? 'none' : 'flex'; $('sgRow').style.display = editing ? 'none' : '';")
sub("saveFood({ name, p, c, f, fi, cal });", "saveFood({ name, p, c, f, fi, cal, ...(num($('f-sg').value) > 0 ? { sg: num($('f-sg').value), sl: $('f-sl').value.trim().slice(0, 30) || '1 serving' } : {}) });")
# typed searches list a saved food with a serving weight once, as a food you can measure, not twice
sub("const saved = S.foods.filter(f => !q || hit(String(f.name).toLowerCase())).slice(0, q ? 5 : 30);", "const saved = S.foods.filter(f => q ? !(f.sg > 0) && hit(String(f.name).toLowerCase()) : true).slice(0, q ? 5 : 30);")
sub('<script src="scan.js"></script>', '<script src="scan.js"></script>\n<script src="myfoods.js"></script>')

assert 'claude.use' not in h, 'leftover claude.use'
open(out, 'w', encoding='utf-8').write(h)
print('ok', len(h))
