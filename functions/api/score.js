// Cloudflare function: /api/score – weekly leaderboard in KV (binding "ANSWERS").
// One KV key per week ("lb:<week>") holds every player's score, so showing the board costs one read.
// POST {device, name, week, score} -> saves the player's score for the week (first one only), returns the board
// GET  ?week=N                     -> returns the board
// GET  ?week=N&key=EXPORT_KEY       -> every player's answers to every question (&format=text for a readable list)

const MAX_SCORE = 500;
const cut = (s, n) => String(s || '').slice(0, n);
const json = (body, status = 200) => new Response(JSON.stringify(body), {status, headers: {'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store'}});
const cleanName = s => cut(String(s || '').replace(/[\u0000-\u001f<>]/g, '').replace(/\s+/g, ' ').trim(), 20);

// the player's answers: [{q, a: typed, n: counted name, p: points, ai: 1 if the AI judged it, x: rejected tries}]
function cleanAnswers(list){
  if (!Array.isArray(list)) return [];
  return list.slice(0, 10).map(r => ({
    q: cut(r && r.q, 140), a: cut(r && r.a, 80), n: cut(r && r.n, 80),
    p: Math.max(0, Math.min(100, Math.floor(Number(r && r.p)) || 0)), ai: r && r.ai ? 1 : 0,
    x: Array.isArray(r && r.x) ? r.x.slice(0, 15).map(v => cut(v, 80)) : []
  }));
}

function answersExport(data, week, text){
  const players = Object.values(data.e || {}).sort((a, b) => b.s - a.s || a.t - b.t);
  const qs = new Map();   // question -> {counted: Map(name -> {n, p, c, ai}), tries: Map(text -> count), none}
  for (const pl of players) for (const r of pl.a || []) {
    const g = qs.get(r.q) || {counted: new Map(), tries: new Map(), none: 0}; qs.set(r.q, g);
    if (r.n) { const k = r.n.toLowerCase(), c = g.counted.get(k) || {n: r.n, p: r.p, c: 0, ai: r.ai}; c.c++; g.counted.set(k, c); } else g.none++;
    for (const x of r.x || []) g.tries.set(x, (g.tries.get(x) || 0) + 1);
  }
  const questions = [...qs].map(([q, g]) => ({
    q, nothing: g.none,
    counted: [...g.counted.values()].sort((a, b) => b.c - a.c).map(c => ({answer: c.n, count: c.c, points: c.p, ai: !!c.ai})),
    rejected: [...g.tries].sort((a, b) => b[1] - a[1]).map(([answer, count]) => ({answer, count}))
  }));
  if (!text) return json({week, players: players.length, questions, players_answers: players.map(pl => ({name: pl.n, score: pl.s, answers: pl.a || []}))});
  const t = ['ŽĎÁRILLION · týden ' + week + ' · ' + players.length + (players.length === 1 ? ' hráč' : players.length >= 2 && players.length <= 4 ? ' hráči' : ' hráčů'), ''];
  for (const q of questions) {
    t.push('== ' + q.q);
    for (const c of q.counted) t.push('  ' + c.count + '× ' + c.answer + ' (' + c.points + ' b.' + (c.ai ? ', AI' : '') + ')');
    if (q.nothing) t.push('  ' + q.nothing + '× nic / vypršel čas');
    if (q.rejected.length) t.push('  neuznané pokusy: ' + q.rejected.map(r => r.answer + (r.count > 1 ? ' ×' + r.count : '')).join(', '));
    t.push('');
  }
  t.push('== Hráči');
  for (const pl of players) t.push(pl.n + ' – ' + pl.s + ' b.: ' + (pl.a || []).map(r => (r.n || r.a || '—') + ' ' + r.p).join(' | '));
  return new Response(t.join('\n'), {headers: {'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store'}});
}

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
  if (!cur) {   // one game a week: only the first score counts, later ones are ignored
    data.e[device] = {n: name, s: score, t: Date.now(), a: cleanAnswers(b.answers)};
    try { await env.ANSWERS.put('lb:' + week, JSON.stringify(data)); }
    catch (e) { await new Promise(r => setTimeout(r, 1100)); await env.ANSWERS.put('lb:' + week, JSON.stringify(data)); }   // KV allows ~1 write/s per key
  }
  return json(board(data, device));
}

export async function onRequestGet({request, env}){
  if (!env.ANSWERS) return json({error: 'KV binding "ANSWERS" is not configured'}, 500);
  const u = new URL(request.url), week = Math.floor(Number(u.searchParams.get('week'))), device = cut(u.searchParams.get('device'), 40);
  if (!(week > 0 && week < 10000)) return json({error: 'bad week'}, 400);
  if (u.searchParams.has('key')) {
    if (!env.EXPORT_KEY || u.searchParams.get('key') !== env.EXPORT_KEY) return json({error: 'forbidden'}, 403);
    return answersExport(await load(env, week), week, u.searchParams.get('format') === 'text');
  }
  return json(board(await load(env, week), device));
}
