# Žďárillion na Cloudflare Pages

`zdarillion-cloudflare.zip` = hra + `_worker.js` (AI hodnocení `/api/judge`, bonusové odpovědi `/api/collect`).

1. Workers & Pages → Create → Pages → **Upload assets**, název projektu např. `zdarillion`, přetáhni ZIP, Deploy.
2. Projekt → Settings → **Bindings**:
   - Add → **Workers AI**, název proměnné `AI`
   - Add → **KV namespace**, název proměnné `ANSWERS`, namespace vytvoř (např. `zdarillion-answers`)
3. Projekt → Settings → **Variables and Secrets** → Add → typ Secret, název `EXPORT_KEY`, hodnota = tvoje heslo.
4. Deployments → nahraj ZIP znovu (bindings platí až pro nový deploy).

Bonusové odpovědi: `https://<projekt>.pages.dev/api/collect?id=velensky&key=<heslo>&format=text`

Po změně hry nebo otázek: `python3 cloudflare/build.py` a nahraj nový ZIP (Create deployment).

## Varianta Worker (bez Pages)

`worker-vse-v-jednom.js` = celá hra + API v jednom souboru.

1. Workers & Pages → Create application → **Start with Hello World!** → název `zdarillion` → Deploy.
2. **Edit code** → smaž vše v `worker.js` → vlož obsah `worker-vse-v-jednom.js` → Deploy.
3. Worker → Settings → **Bindings**: Workers AI `AI`, KV namespace `ANSWERS`.
4. Worker → Settings → **Variables and Secrets**: Secret `EXPORT_KEY`.
