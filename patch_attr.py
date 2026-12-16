s = open('index.html').read()
old = "        source: a.source, medium: a.medium, campaign: a.campaign,"
new = ("        source: a.source || (window.OBattr||{}).utm_source || '',"
       " medium: a.medium || (window.OBattr||{}).utm_medium || '',"
       " campaign: a.campaign || (window.OBattr||{}).utm_campaign || '',")
print('payload line found:', old in s)
s = s.replace(old, new, 1)
open('index.html', 'w').write(s)
print('attribution patched:', new[:40] in s)
