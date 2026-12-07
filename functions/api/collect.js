// Cloudflare Pages Function: /api/collect
// POST {id, week, device, answer} -> stores one bonus answer in KV (binding "ANSWERS", see wrangler.toml);
//      one answer per device and question id: the first one is kept, later ones are ignored
// GET  ?id=velensky&key=…  -> all answers grouped and counted (needs env var EXPORT_KEY)
//      add &format=text for a plain list

const cut = (s, n) => String(s || '').slice(0, n);
const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
const json = (body, status = 200) => new Response(JSON.stringify(body, null, 1), {status, headers: {'content-type': 'application/json; charset=utf-8'}});
const ID = /^[a-z0-9-]{1,40}$/;

export async function onRequestPost({request, env}){
  if (!env.ANSWERS) return json({error: 'KV binding "ANSWERS" is not configured'}, 500);
  let b; try { b = await request.json(); } catch (e) { return json({error: 'bad json'}, 400); }
  const id = cut(b.id, 40), answer = cut(b.answer, 80).trim(), week = Number(b.week) || 0, device = cut(b.device, 40);
  if (!ID.test(id) || !answer || !/^[a-z0-9]{8,40}$/.test(device)) return json({error: 'bad input'}, 400);
  const k = id + ':' + device;
  if (await env.ANSWERS.get(k) !== null) return json({ok: true, already: true});
  // the answer also lives in the key's metadata, so the export can read everything with list() alone
  await env.ANSWERS.put(k, answer, {metadata: {a: answer, w: week}});
  return json({ok: true});
}

export async function onRequestGet({request, env}){
  const u = new URL(request.url), id = u.searchParams.get('id') || '';
  if (!env.EXPORT_KEY || u.searchParams.get('key') !== env.EXPORT_KEY) return json({error: 'forbidden'}, 403);
  if (!env.ANSWERS) return json({error: 'KV binding "ANSWERS" is not configured'}, 500);
  if (!ID.test(id)) return json({error: 'bad id'}, 400);
  const groups = new Map(); let total = 0, cursor;
  do {
    const page = await env.ANSWERS.list({prefix: id + ':', cursor});
    for (const k of page.keys) {
      const a = (k.metadata && k.metadata.a) || '', n = norm(a); if (!n) continue;
      total++;
      const g = groups.get(n) || {answer: a, count: 0, variants: new Set()};
      g.count++; g.variants.add(a); groups.set(n, g);
    }
    cursor = page.list_complete ? null : page.cursor;
  } while (cursor);
  const rows = [...groups.values()].sort((a, b) => b.count - a.count).map(g => ({answer: g.answer, count: g.count, variants: [...g.variants].slice(0, 10)}));
  if (u.searchParams.get('format') === 'text')
    return new Response(id + ' – ' + total + (total === 1 ? ' odpověď' : total >= 2 && total <= 4 ? ' odpovědi' : ' odpovědí') + '\n\n' + rows.map(r => r.count + '× ' + r.answer).join('\n'), {headers: {'content-type': 'text/plain; charset=utf-8'}});
  return json({id, total, distinct: rows.length, answers: rows});
}
