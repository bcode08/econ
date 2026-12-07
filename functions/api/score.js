// Cloudflare function: /api/score – weekly leaderboard in KV (binding "ANSWERS").
// One KV key per week ("lb:<week>") holds every player's best score, so showing the board costs one read.
// POST {device, name, week, score} -> saves the player's best for the week, returns the board
// GET  ?week=N                     -> returns the board

const MAX_SCORE = 500;
const cut = (s, n) => String(s || '').slice(0, n);
const json = (body, status = 200) => new Response(JSON.stringify(body), {status, headers: {'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store'}});
const cleanName = s => cut(String(s || '').replace(/[\u0000-\u001f<>]/g, '').replace(/\s+/g, ' ').trim(), 20);

function board(data, device){
  const rows = Object.entries(data.e || {}).map(([d, x]) => ({d, n: x.n, s: x.s, t: x.t}))
    .sort((a, b) => b.s - a.s || a.t - b.t);
  const rank = device ? rows.findIndex(r => r.d === device) + 1 : 0;
  return {
    players: rows.length,
    top: rows.slice(0, 20).map((r, i) => ({rank: i + 1, name: r.n, score: r.s, me: r.d === device})),
    me: rank ? {rank, name: rows[rank - 1].n, score: rows[rank - 1].s} : null
  };
}

async function load(env, week){
  return (await env.ANSWERS.get('lb:' + week, {type: 'json'})) || {e: {}};
}

export async function onRequestPost({request, env}){
  if (!env.ANSWERS) return json({error: 'KV binding "ANSWERS" is not configured'}, 500);
  let b; try { b = await request.json(); } catch (e) { return json({error: 'bad json'}, 400); }
  const device = cut(b.device, 40), name = cleanName(b.name), week = Math.floor(Number(b.week)), score = Math.floor(Number(b.score));
  if (!/^[a-z0-9]{8,40}$/.test(device) || !name || !(week > 0 && week < 10000)) return json({error: 'bad input'}, 400);
  if (!(score >= 0 && score <= MAX_SCORE) || score % 5) return json({error: 'bad score'}, 400);
  const data = await load(env, week), cur = data.e[device];
  if (!cur || score > cur.s || cur.n !== name) {
    data.e[device] = {n: name, s: cur ? Math.max(cur.s, score) : score, t: cur && cur.s >= score ? cur.t : Date.now()};
    try { await env.ANSWERS.put('lb:' + week, JSON.stringify(data)); }
    catch (e) { await new Promise(r => setTimeout(r, 1100)); await env.ANSWERS.put('lb:' + week, JSON.stringify(data)); }   // KV allows ~1 write/s per key
  }
  return json(board(data, device));
}

export async function onRequestGet({request, env}){
  if (!env.ANSWERS) return json({error: 'KV binding "ANSWERS" is not configured'}, 500);
  const u = new URL(request.url), week = Math.floor(Number(u.searchParams.get('week'))), device = cut(u.searchParams.get('device'), 40);
  if (!(week > 0 && week < 10000)) return json({error: 'bad week'}, 400);
  return json(board(await load(env, week), device));
}
