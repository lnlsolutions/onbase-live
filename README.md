# ONBASE live waitlist + dashboard

- `index.html` — public waitlist page ads point to. Captures name, mobile, ZIP, role, goal, and the ad's UTM tags, then posts to the `onbaseApi` backend function.
- `dashboard.html` — live ops dashboard. Reads real leads from `onbaseApi` (Base44 entity `OnbaseLead`), shows source attribution, daily trend, status updates and HubSpot sync.

Backend: `https://superagent-c4c9cb88.base44.app/functions/onbaseApi`

Ad URL pattern: `https://lnlsolutions.github.io/onbase-live/?src=meta&utm_campaign=waitlist-jan`
