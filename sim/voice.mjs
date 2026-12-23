// Places a REAL web call through the public call page. A synthetic voice answers each time Asha stops talking.
// Usage: node sim/voice.mjs "Voice name" "first reply" "second reply" ...
import { spawn, execFileSync } from 'child_process'; import os from 'os'; import fs from 'fs'; import path from 'path';
const [voice, ...lines] = process.argv.slice(2), url = process.env.PAGE || 'https://siddhantbassi-commits.github.io/bajaj-emi-voice-agent/';
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'voice-')), port = 9300 + Math.floor(Math.random() * 500), sleep = ms => new Promise(r => setTimeout(r, ms));
const clips = lines.map((l, i) => { const f = path.join(dir, `${i}.m4a`), v = /[\u0900-\u097f]/.test(l) ? 'Lekha' : voice; execFileSync('say', ['-v', v, '-r', '165', '-o', f, '--file-format=m4af', '--data-format=aac', l]); return fs.readFileSync(f).toString('base64') });
const c = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}/p`, '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: 'ignore' });
let t; for (let i = 0; i < 40 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page') } catch {} }
const w = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => w.onopen = r); let n = 0; const wait = {}; const t0 = Date.now(), log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1), ...a);
w.onmessage = e => { const m = JSON.parse(e.data); if (m.id) wait[m.id]?.(m.result) };
const cmd = (method, params = {}) => new Promise(r => { wait[++n] = r; w.send(JSON.stringify({ id: n, method, params })) });
const js = async x => (await cmd('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true, userGesture: true }))?.result?.value;
await cmd('Runtime.enable'); await cmd('Page.enable');
await cmd('Page.addScriptToEvaluateOnNewDocument', { source: `const ctx=new AudioContext({sampleRate:48000}),out=ctx.createMediaStreamDestination();{const o=ctx.createConstantSource(),g=ctx.createGain();g.gain.value=.00001;o.connect(g).connect(out);o.start()}
navigator.mediaDevices.getUserMedia=async()=>{await ctx.resume();return out.stream.clone()};window.sayClip=async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));const a=await ctx.decodeAudioData(u.buffer);const s=ctx.createBufferSource();s.buffer=a;s.connect(out);s.start();return a.duration};window.vol=0;window.lastLoud=Date.now()` });
await cmd('Page.navigate', { url }); await sleep(2500);
await js("document.getElementById('go').click()"); await js("(async()=>{for(let i=0;i<80&&!(typeof call!=='undefined'&&call);i++)await new Promise(r=>setTimeout(r,100));call.on('volume-level',v=>{if(v>.01)window.lastLoud=Date.now()})})()");
let shown = 0, next = 0, st = '', saidAt = 0;
while (Date.now() - t0 < 170000) { await sleep(200);
  const s = JSON.parse(await js("JSON.stringify({s:document.getElementById('status').textContent,q:Date.now()-lastLoud,t:call.getTranscript().map(l=>[l.role,l.text])})"));
  if (s.s !== st) log('STATUS', st = s.s); if (s.t.length > shown) { s.t.slice(shown).forEach(l => { log(l[0] === 'user' ? '  HEARD' : 'ASHA', l[1]); if (l[0] !== 'user') globalThis.free = Date.now() + 1200 + l[1].length * 78 }); shown = s.t.length }
  if (/ended|could not|other calls|blocked/.test(s.s)) break;
  const last = s.t.at(-1); if (last?.[0] === 'assistant' && s.q > 700 && Date.now() > globalThis.free && Date.now() - saidAt > 5000 && next < clips.length && s.t.length > (globalThis.mark ?? 0)) { log('  SAID', lines[next]); globalThis.mark = s.t.length; const d = await js(`sayClip('${clips[next++]}')`); saidAt = Date.now() + d * 1000 } 
  if (next >= clips.length && Date.now() - saidAt > 14000) break; }
log('run', await js('call.getRunId()')); await js('call.stop()'); await sleep(800); c.kill(); await sleep(400); fs.rmSync(dir, { recursive: true, force: true }); process.exit(0);
