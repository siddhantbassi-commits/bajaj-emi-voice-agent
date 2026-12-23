// Runs scripted calls against the REAL Bolna agent over its text chat socket (real model, real tools, real loan API).
// Usage: python3 sim/run_live.py ...   (that script feeds cases in on stdin and grades the output)
import fs from 'fs';
const [agent, key] = [process.env.AGENT_ID, process.env.BOLNA_API_KEY];
const { jobs, waits, workers } = JSON.parse(fs.readFileSync(0, 'utf8'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function call(job, tries = 0) {
  const log = [], t0 = Date.now(); let last = Date.now(), open = false, buf = '', closed = false;
  const w = new WebSocket(`wss://ws.bolna.ai/chat/v1/${agent}?auth_token=${key}`);
  w.onmessage = e => { let m; try { m = JSON.parse(e.data) } catch { return } last = Date.now();
    if (m.data === '<beginning_of_stream>') { open = true; buf = ''; }
    else if (m.data === '<end_of_stream>') { open = false; if (buf.trim()) log.push({ who: 'A', text: buf.trim(), ms: Date.now() }); buf = ''; }
    else buf += m.data ?? ''; };
  w.onclose = () => { closed = true }; w.onerror = () => { closed = true };
  const quiet = async from => { const s = Date.now();
    while (Date.now() - s < 25000 && !closed) { await sleep(60);
      const n = log.slice(from).filter(x => x.who === 'A'); const waiting = !n.length || waits.some(p => n.at(-1).text.endsWith(p));
      const transferring = n.length && /connecting you to a colleague|सहकर्मी से जोड़/.test(n.at(-1).text);
      if (!open && n.length && Date.now() - last > (transferring ? 5000 : waiting ? 12000 : 800)) return; } };
  await quiet(0);
  if (closed && !log.length && tries < 12) { await sleep(3000 + 3000 * Math.random()); return call(job, tries + 1) } // over the account's concurrency limit
  for (const say of job.say) { if (closed) { log.push({ who: 'X', text: 'socket closed before: ' + say }); break }
    const from = log.length; log.push({ who: 'U', text: say, ms: Date.now() }); last = Date.now();
    w.send(JSON.stringify({ type: 'text', data: say })); await quiet(from + 1);
    if (log.slice(from + 1).some(x => /connecting you to a colleague now|सहकर्मी से जोड़/.test(x.text))) break; }
  try { w.close() } catch {}
  return { ...job, start: t0, end: Date.now(), log };
}
const out = []; let i = 0;
await Promise.all(Array.from({ length: Math.min(workers, jobs.length) }, async (_, k) => { await sleep(k * 250); while (i < jobs.length) out.push(await call(jobs[i++])) }));
process.stdout.write(JSON.stringify(out)); process.exit(0);
