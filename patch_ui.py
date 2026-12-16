MOD = r'''
<script>
/* ONBASE: Google portal, notification bell and the task list Steve needs to clear. */
(function(){
  var TKEY = 'onbase_token';
  var FN = {
    conn: 'https://superagent-c4c9cb88.base44.app/functions/onbaseConnections',
    geo:  'https://superagent-c4c9cb88.base44.app/functions/onbaseGeo',
    goog: 'https://superagent-c4c9cb88.base44.app/functions/onbaseGoogle'
  };
  function tk(){ try { return localStorage.getItem(TKEY) || '' } catch(e) { return '' } }
  function post(url, payload){
    return fetch(url, { method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(Object.assign({ token: tk() }, payload || {})) })
      .then(function(r){ return r.json() }).catch(function(){ return { ok:false } });
  }

  var css = document.createElement('style');
  css.textContent = '.bell{position:relative;background:var(--panel-2);border:1px solid var(--line);border-radius:12px;color:var(--ink);width:44px;height:44px;display:grid;place-items:center;font-size:16px;cursor:pointer}'
    + '.bell b{position:absolute;top:-5px;right:-5px;background:#FF6A00;color:#120800;font-size:10.5px;font-weight:800;min-width:18px;height:18px;border-radius:9px;display:grid;place-items:center;padding:0 4px}'
    + '.taskrow{display:flex;gap:12px;align-items:flex-start;padding:14px 0;border-bottom:1px solid var(--line)}'
    + '.taskrow:last-child{border-bottom:0}'
    + '.taskrow .tk-t{font-weight:700;font-size:14.5px;margin:0 0 3px}'
    + '.taskrow .tk-w{color:var(--muted);font-size:12.5px;line-height:1.5;margin:0}'
    + '.taskrow .tk-a{margin-left:auto;white-space:nowrap;background:#FF6A00;color:#120800;border:0;border-radius:10px;padding:10px 13px;font-weight:800;font-size:12.5px;cursor:pointer;min-height:40px}'
    + '.taskrow.done .tk-a{background:transparent;color:var(--muted);border:1px solid var(--line)}'
    + '.gcard{border:1px solid var(--line);border-radius:16px;padding:16px;background:var(--panel);margin-bottom:14px}'
    + '.gcard h3{margin:0 0 6px;font-size:15px}'
    + '.gcard p{color:var(--muted);font-size:12.5px;margin:0 0 12px;line-height:1.5}'
    + '.gbtn{background:#FF6A00;color:#120800;border:0;border-radius:12px;padding:13px 16px;font-weight:800;font-size:14px;width:100%;cursor:pointer;min-height:46px}'
    + '.gbtn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);margin-top:8px}'
    + '.gpoll{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--muted);margin-top:10px}'
    + '.gpoll i{width:8px;height:8px;border-radius:50%;background:#6b7078;display:inline-block}'
    + '.gpoll.on i{background:#FF6A00}';
  document.head.appendChild(css);

  var bar = document.querySelector('.bar');
  var bell = document.createElement('button');
  bell.className = 'bell'; bell.id = 'obBell'; bell.setAttribute('aria-label','What Steve needs to do');
  bell.innerHTML = '<span>&#128276;</span><b id="obBellN" style="display:none">0</b>';
  var menu = document.getElementById('menuBtn');
  if (bar && menu) bar.insertBefore(bell, menu);

  var panel = document.querySelector('.drawer .panel');
  var tasksBtn = document.createElement('button');
  tasksBtn.className = 'nav'; tasksBtn.setAttribute('data-go','tasks'); tasksBtn.textContent = 'Tasks for Steve';
  if (panel) {
    var connNav = panel.querySelector('[data-go="connections"]');
    if (connNav && connNav.parentNode) connNav.parentNode.insertBefore(tasksBtn, connNav.nextSibling);
    else panel.appendChild(tasksBtn);
  }

  var main = document.querySelector('main') || document.getElementById('app');
  var sec = document.createElement('section');
  sec.id = 'v-tasks'; sec.className = 'hide';
  sec.innerHTML = '<h1>Tasks</h1><p class="sub">What Steve still needs to do before the ads and tracking run on their own.</p><div class="card" id="taskList"></div>';
  if (main) main.appendChild(sec);

  var connView = document.getElementById('v-connections');
  if (connView) {
    var g = document.createElement('div');
    g.className = 'gcard';
    g.innerHTML = '<h3>Google</h3><p>Sign in once so Tag Manager and Analytics can be created and read for ONBASE.</p>'
      + '<button class="gbtn" id="gSign">Sign in with Google</button>'
      + '<div class="gpoll" id="gPoll"><i></i><span id="gTxt">Not connected</span></div>'
      + '<div id="gSetup" style="display:none;margin-top:12px"><p>One-time setup: paste the Google OAuth client ID and secret, then the button above signs in for good.</p>'
      + '<input id="gCid" placeholder="client id" style="width:100%;margin:6px 0;padding:12px;border-radius:10px;border:1px solid var(--line);background:var(--panel-2);color:var(--ink)">'
      + '<input id="gCsec" placeholder="client secret" style="width:100%;margin:6px 0;padding:12px;border-radius:10px;border:1px solid var(--line);background:var(--panel-2);color:var(--ink)">'
      + '<button class="gbtn ghost" id="gSave">Save Google app</button></div>';
    var h = connView.querySelector('h1');
    if (h && h.nextSibling) connView.insertBefore(g, h.nextSibling); else connView.insertBefore(g, connView.firstChild);
  }

  var S = { hubspot:false, meta:false, tiktok:false, telnyx:false, gmail:false, gtm:'', ga4:'', gConnected:false, gEmail:'' };

  function items(){
    return [
      { done:S.gConnected, title:'Sign in to Google', why:'Needed before Tag Manager and Analytics exist for ONBASE.', go:'connections' },
      { done:!!S.gtm, title:'Add the GTM container and GA4 ID', why:'Paste both in Tracking and every tag starts reporting.', go:'tracking' },
      { done:S.hubspot, title:'Connect HubSpot', why:'His portal is the system of record for the waitlist.', go:'connections' },
      { done:S.meta, title:'Connect Meta Ads', why:'Live spend, cost per waitlist and ZIP breakdowns come from here.', go:'connections' },
      { done:S.tiktok, title:'Connect TikTok Ads', why:'Only needed if he runs TikTok, and it is ready.', go:'connections' },
      { done:S.gmail, title:'Connect his Gmail', why:'Lets the dashboard send and read mail in his name.', go:'connections' },
      { done:S.telnyx, title:'Add Telnyx when sending starts', why:'Texts and calls route through Telnyx.', go:'connections' }
    ];
  }

  function render(){
    var list = document.getElementById('taskList'); if (!list) return;
    var rows = items();
    var pending = rows.filter(function(r){ return !r.done });
    var n = document.getElementById('obBellN');
    if (n) { n.textContent = pending.length; n.style.display = pending.length ? 'grid' : 'none'; }
    list.innerHTML = rows.map(function(r){
      return '<div class="taskrow ' + (r.done ? 'done' : '') + '"><div><p class="tk-t">' + r.title + '</p><p class="tk-w">' + r.why + '</p></div>'
        + '<button class="tk-a" data-goto="' + r.go + '">' + (r.done ? 'Done' : 'Open') + '</button></div>';
    }).join('');
    Array.prototype.forEach.call(list.querySelectorAll('[data-goto]'), function(b){
      b.onclick = function(){ showTab(b.getAttribute('data-goto')) };
    });
  }

  function showTab(v){
    ['overview','ads','leads','connections','geo','tracking','tasks'].forEach(function(k){
      var el = document.getElementById('v-' + k); if (el) el.classList.toggle('hide', k !== v);
    });
    Array.prototype.forEach.call(document.querySelectorAll('.drawer button.nav[data-go]'), function(b){
      b.classList.toggle('on', b.getAttribute('data-go') === v);
    });
    var d = document.getElementById('drawer'); if (d) d.classList.remove('open');
    window.scrollTo({ top:0, behavior:'smooth' });
    if (v === 'tasks') load();
  }

  function load(){
    return Promise.all([
      post(FN.conn, { action:'status' }),
      post(FN.geo, { action:'get' }),
      post(FN.goog, { action:'status' })
    ]).then(function(r){
      var c = r[0] || {}, g = r[1] || {}, gg = r[2] || {};
      ((c.sources) || []).forEach(function(s){ if (s.provider in S) S[s.provider] = !!s.saved; });
      var t = g.tracking || {}; S.gtm = t.gtm_id || ''; S.ga4 = t.ga4_id || '';
      S.gConnected = !!gg.connected; S.gEmail = gg.email || '';
      var poll = document.getElementById('gPoll'), txt = document.getElementById('gTxt');
      if (poll && txt) {
        poll.classList.toggle('on', S.gConnected);
        txt.textContent = S.gConnected ? ('Connected as ' + (S.gEmail || 'Google account')) : 'Not connected';
      }
      var setup = document.getElementById('gSetup');
      if (setup && !S.gConnected && gg.has_client === false) setup.style.display = 'block';
      render();
    });
  }

  document.addEventListener('click', function(e){
    var t = e.target;
    if (t && t.id === 'gSign') {
      post(FN.goog, { action:'start' }).then(function(d){
        if (d && d.url) { window.open(d.url, '_blank'); setTimeout(load, 1500); }
        else { var s = document.getElementById('gSetup'); if (s) s.style.display = 'block'; }
      });
    }
    if (t && t.id === 'gSave') {
      var cid = (document.getElementById('gCid') || {}).value || '';
      var csec = (document.getElementById('gCsec') || {}).value || '';
      post(FN.goog, { action:'saveApp', client_id:cid, client_secret:csec, redirect_uri: FN.goog + '?action=callback' }).then(load);
    }
    if (t && t.id === 'obBell') { showTab('tasks'); }
  });

  tasksBtn.onclick = function(){ showTab('tasks') };

  document.addEventListener('click', function(e){
    var b = (e.target && e.target.closest) ? e.target.closest('.drawer button.nav[data-go]') : null;
    if (b && b.getAttribute('data-go') !== 'tasks') {
      var s = document.getElementById('v-tasks'); if (s) s.classList.add('hide');
    }
  }, true);

  var tries = 0;
  var iv = setInterval(function(){
    tries++;
    var app = document.getElementById('app');
    if (app && !app.classList.contains('hide')) { clearInterval(iv); load(); }
    if (tries > 40) clearInterval(iv);
  }, 500);
})();
</script>
'''

s = open('dashboard.html').read()
if 'Tasks for Steve' in s:
    print('already patched')
else:
    i = s.rfind('</body>')
    open('dashboard.html', 'w').write(s[:i] + MOD + s[i:])
    print('module inserted at', i)
