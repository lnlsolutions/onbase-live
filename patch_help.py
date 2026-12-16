import io

module = r"""
<script>
/* ONBASE guided setup: every credential card gets the exact page to open and a one-tap paste. */
(function(){
  var LINKS = {
    hubspot: {url:'https://app.hubspot.com/private-apps', label:'Open HubSpot private apps',
      steps:['Open HubSpot private apps','Create an app, give it contacts scope','Open the Access token tab, copy it','Tap Paste here']},
    meta: {url:'https://business.facebook.com/settings/system-users', label:'Open Meta system users',
      steps:['Open Meta Business settings','Pick a system user, generate a token','Tick ads_read and ads_management','Copy the token, tap Paste here']},
    tiktok: {url:'https://business-api.tiktok.com/portal', label:'Open TikTok developer portal',
      steps:['Open the TikTok developer portal','Open your app, copy the access token','Copy the advertiser ID from Ads Manager','Tap Paste here for each']},
    gmail: {url:'https://myaccount.google.com/apppasswords', label:'Open Google app passwords',
      steps:['Open Google app passwords','Name it ONBASE, create it','Copy the 16 character password','Tap Paste here']},
    telnyx: {url:'https://portal.telnyx.com/#/app/api-keys', label:'Open Telnyx API keys',
      steps:['Open Telnyx API keys','Create a key named ONBASE','Copy it, tap Paste here']}
  };

  function card(prov){ return document.querySelector('#v-connections .card[data-prov="' + prov + '"]') }

  function pasteInto(input, btn){
    function done(txt){
      if(!txt){ btn.textContent = 'Nothing on the clipboard'; return }
      input.value = String(txt).trim();
      input.dispatchEvent(new Event('input', {bubbles:true}));
      btn.textContent = 'Pasted';
      setTimeout(function(){ btn.textContent = 'Paste here' }, 1800);
    }
    if(navigator.clipboard && navigator.clipboard.readText){
      navigator.clipboard.readText().then(done).catch(function(){
        btn.textContent = 'Tap the field and paste';
        input.focus();
      });
    } else {
      btn.textContent = 'Tap the field and paste';
      input.focus();
    }
  }

  function build(prov){
    var c = card(prov); if(!c || c.getAttribute('data-help') === '1') return;
    var L = LINKS[prov]; if(!L) return;
    c.setAttribute('data-help','1');
    var box = document.createElement('div');
    box.className = 'help';
    var html = '<div class="help-steps"><b>Three taps and it is done</b><ol>';
    L.steps.forEach(function(s){ html += '<li>' + s + '</li>' });
    html += '</ol></div><div class="help-btns">'
      + '<a class="help-btn ghost" href="' + L.url + '" target="_blank" rel="noopener">' + L.label + '</a>'
      + '<button class="help-btn" data-paste="' + prov + '" type="button">Paste here</button></div>';
    box.innerHTML = html;
    var anchor = c.querySelector('button');
    if(anchor && anchor.parentNode) anchor.parentNode.insertBefore(box, anchor);
    else c.appendChild(box);
  }

  function buildAll(){ Object.keys(LINKS).forEach(build); }

  document.addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('[data-paste]') : null;
    if(!b) return;
    var prov = b.getAttribute('data-paste');
    var c = card(prov); if(!c) return;
    var input = c.querySelector('input');
    if(input) pasteInto(input, b);
  });

  /* IDs: show exactly where each one lives, no guessing */
  function idHelp(){
    var t = document.getElementById('v-tracking'); if(!t || t.getAttribute('data-help') === '1') return;
    t.setAttribute('data-help','1');
    var box = document.createElement('div');
    box.className = 'card';
    box.innerHTML = '<h3>Where these two live</h3>'
      + '<p class="h">Tag Manager: the ID sits top right in the container, looks like GTM-ABC1234. Analytics: Admin, then Data streams, then your web stream, the ID looks like G-ABC1234XYZ.</p>'
      + '<div class="help-btns">'
      + '<a class="help-btn ghost" href="https://tagmanager.google.com/" target="_blank" rel="noopener">Open Tag Manager</a>'
      + '<a class="help-btn ghost" href="https://analytics.google.com/" target="_blank" rel="noopener">Open Analytics</a>'
      + '</div>'
      + '<p class="h" style="margin-top:10px">If Steve signs in with Google at the top of Connections, we create both of these for him and these fields fill themselves.</p>';
    var h = t.querySelector('h1');
    if(h && h.nextSibling) t.insertBefore(box, h.nextSibling); else t.appendChild(box);
  }

  var css = document.createElement('style');
  css.textContent = '.help{margin:12px 0 4px;border-top:1px solid var(--line);padding-top:12px}'
    + '.help-steps{font-size:12.5px;color:var(--muted);line-height:1.6}'
    + '.help-steps b{display:block;color:var(--ink);font-size:13px;margin-bottom:4px}'
    + '.help-steps ol{margin:0;padding-left:18px}'
    + '.help-btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}'
    + '.help-btn{flex:1 1 46%;min-height:44px;border-radius:12px;border:0;background:var(--orange,#FF6A00);color:#120800;font-weight:800;font-size:13px;display:grid;place-items:center;text-decoration:none;padding:0 12px;cursor:pointer}'
    + '.help-btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}';
  document.head.appendChild(css);

  var tries = 0, iv = setInterval(function(){
    tries++;
    var app = document.getElementById('app');
    if(app && !app.classList.contains('hide')){ clearInterval(iv); buildAll(); idHelp(); }
    if(tries > 40) clearInterval(iv);
  }, 500);

  /* rebuild when the connections tab is opened, in case it was rendered later */
  document.addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('.drawer button.nav[data-go]') : null;
    if(b && b.getAttribute('data-go') === 'connections') setTimeout(buildAll, 300);
  }, true);
})();
</script>
"""

s = open('dashboard.html').read()
if 'guided setup' in s:
    print('already patched')
else:
    i = s.rfind('</body>')
    s = s[:i] + module + s[i:]
    open('dashboard.html', 'w').write(s)
    print('guided setup inserted')
