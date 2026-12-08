// Cloudflare Pages Function: POST /api/judge
// Rates a quiz answer that is not in the question's list, using Workers AI (binding "AI", see wrangler.toml).
// Results are cached per question + answer in KV ("ANSWERS", key "j3:…", bump the prefix when the scoring rules change), so every player gets the same points
// and each distinct answer costs the AI only once.

const MODEL = '@cf/meta/llama-3.3-70b-instruct-fp8-fast';
const BACKUP = '@cf/meta/llama-3.1-8b-instruct-fast';   // ~10× cheaper, used when the big model fails (e.g. the daily free limit is near)
const POINTS = [10, 15, 30, 60, 85];   // 100 only from the hand-picked lists in questions.js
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
      '3) points: exactly one of 10, 15, 30, 60, 85. Be stingy: most answers get 10–30. ' +
      'Points reward answers that FIT the question well and are still uncommon – not randomness. ' +
      'A random or absurd answer that does not really fit the question (a statue, an iron, a golf club, a world war) is still valid but always gets exactly 15, ' +
      'however original it is. 10 = the most obvious answers; 15 = common, or not fitting; 30 = fitting and fairly common; ' +
      '60 = clearly fitting and only some people would think of it; 85 = rare, only for a clever, well-fitting answer. ' +
      'Never give 100 (that is reserved for answers hand-picked by the quiz author).\n' +
      '4) why: one short sentence in Czech for the player, friendly and a bit funny.\n' +
      'Reply with JSON only: {"valid":true,"name":"…","points":10,"why":"…"}'},
    {role: 'user', content:
      'Otázka: ' + q + '\n' +
      (context ? 'Kontext: ' + context + '\n' : '') +
      (calibration ? 'Už obodované odpovědi (pro kalibraci):\n' + calibration + '\n' : '') +
      'Odpověď hráče: „' + answer + '“'}
  ];
}

async function hash(s){
  const d = await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s));
  return [...new Uint8Array(d)].slice(0, 6).map(b => b.toString(16).padStart(2, '0')).join('');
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

  const kv = env.ANSWERS, na = norm(answer);
  const ck = 'j3:' + (await hash(norm(q))) + ':' + cut(na, 400);
  if (kv && na) { const hit = await kv.get(ck, {type: 'json'}).catch(() => null); if (hit) return json(hit); }

  const ask = model => env.AI.run(model, {
    messages: prompt(q, context, answer, calibration),
    max_tokens: 200, temperature: 0.2,
    response_format: {type: 'json_schema', json_schema: SCHEMA}
  }).then(parse);
  let r;
  try { r = await ask(MODEL); }
  catch (e) {
    try { r = await ask(BACKUP); }
    catch (e2) { return json({error: 'ai failed', detail: cut(e2 && e2.message, 200)}, 502); }
  }
  if (!r.name) r.name = answer;
  if (kv && na) waitUntil(kv.put(ck, JSON.stringify(r), {expirationTtl: 60 * 60 * 24 * 60}).catch(() => {}));
  return json(r);
}
