// Cloudflare Pages Function: POST /api/judge
// Rates a quiz answer that is not in the question's list, using Workers AI (binding "AI", see wrangler.toml).
// Results are cached per question + answer, so every player gets the same points and the free quota lasts.

const MODEL = '@cf/meta/llama-3.3-70b-instruct-fp8-fast';
const POINTS = [10, 15, 30, 60, 85, 100];
const cut = (s, n) => String(s || '').slice(0, n);
const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
const json = (body, status = 200) => new Response(JSON.stringify(body), {status, headers: {'content-type': 'application/json; charset=utf-8'}});

const SCHEMA = {
  type: 'object',
  properties: {
    valid: {type: 'boolean'},
    name: {type: 'string'},
    points: {type: 'integer'},
    why: {type: 'string'}
  },
  required: ['valid', 'name', 'points', 'why']
};

function prompt(q, context, answer, calibration){
  return [
    {role: 'system', content:
      'You are the judge of a Czech quiz game in the style of Krillion: rarer answers score more points. ' +
      'You get a question, context and one answer typed by a high-school student. Decide:\n' +
      '1) valid: is it an acceptable answer to the question according to the context? Tolerate typos, missing diacritics, slang and short phrasing. ' +
      'Nonsense, insults, gibberish or answers unrelated to the question are NOT valid.\n' +
      '2) name: a short, correctly spelled canonical Czech name of the answer (2–6 words, capitalised first letter). ' +
      'Answers that mean the same thing must get the same name (e.g. "pivko", "pivo", "plechovka piva" -> "Pivo").\n' +
      '3) points: how rare the answer is among students: exactly one of 10, 15, 30, 60, 85, 100. ' +
      '10 = the first thing almost everyone says; 15–30 = common; 60 = only some people think of it; 85 = unusual but fitting; 100 = brilliant, almost nobody would say it.\n' +
      '4) why: one short sentence in Czech for the player, friendly and a bit funny.\n' +
      'Reply with JSON only: {"valid":true,"name":"…","points":10,"why":"…"}'},
    {role: 'user', content:
      'Otázka: ' + q + '\n' +
      (context ? 'Kontext: ' + context + '\n' : '') +
      (calibration ? 'Už obodované odpovědi (pro kalibraci):\n' + calibration + '\n' : '') +
      'Odpověď hráče: „' + answer + '“'}
  ];
}

function parse(out){
  let r = out && out.response !== undefined ? out.response : out;
  if (typeof r === 'string') { const m = r.match(/\{[\s\S]*\}/); r = m ? JSON.parse(m[0]) : null; }
  if (!r || typeof r !== 'object') throw new Error('bad model output');
  const n = Number(r.points) || 10;
  return {
    valid: r.valid === true || r.valid === 'true',
    name: cut(r.name, 80).trim(),
    points: POINTS.reduce((a, b) => Math.abs(b - n) < Math.abs(a - n) ? b : a),
    why: cut(r.why, 200).trim()
  };
}

export async function onRequestPost({request, env, waitUntil}){
  let b;
  try { b = await request.json(); } catch (e) { return json({error: 'bad json'}, 400); }
  const q = cut(b.q, 140), context = cut(b.context, 1200), answer = cut(b.answer, 80).trim(), calibration = cut(b.calibration, 1500);
  if (!q || !answer) return json({error: 'missing q or answer'}, 400);
  if (!env.AI) return json({error: 'Workers AI binding "AI" is not configured'}, 500);

  const cache = caches.default;
  const ck = new Request('https://zdarillion-judge.cache/' + encodeURIComponent(norm(q)) + '/' + encodeURIComponent(norm(answer)));
  const hit = await cache.match(ck);
  if (hit) return new Response(hit.body, {headers: {'content-type': 'application/json; charset=utf-8', 'x-cache': 'hit'}});

  let r;
  try {
    const out = await env.AI.run(MODEL, {
      messages: prompt(q, context, answer, calibration),
      max_tokens: 200, temperature: 0.2,
      response_format: {type: 'json_schema', json_schema: SCHEMA}
    });
    r = parse(out);
  } catch (e) {
    return json({error: 'ai failed', detail: cut(e && e.message, 200)}, 502);
  }
  if (!r.name) r.name = answer;
  const res = json(r);
  const store = new Response(JSON.stringify(r), {headers: {'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=2592000'}});
  waitUntil(cache.put(ck, store));
  return res;
}
