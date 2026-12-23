// Places a REAL web call through the public call page, with a synthetic voice as the microphone.
// Usage: node sim/voice.mjs <audio.wav> [seconds] [url]
import { spawn } from 'child_process'; import os from 'os'; import fs from 'fs'; import path from 'path';
const [wav, secs = '60', url = 'https://siddhantbassi-commits.github.io/bajaj-emi-voice-agent/'] = process.argv.slice(2);
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'voice-')), port = 9300 + Math.floor(Math.random() * 500), sleep = ms => new Promise(r => setTimeout(r, ms));
const c = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
  `--use-file-for-fake-audio-capture=${path.resolve(wav)}%noloop`, '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: 'ignore' });
let t; for (let i = 0; i < 40 && !t; i++) { await sleep(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page') } catch {} }
const w = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => w.onopen = r); let n = 0; const wait = {}; const t0 = Date.now(), log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1), ...a);
w.onmessage = e => { const m = JSON.parse(e.data); if (m.id) wait[m.id]?.(m.result); if (m.method === 'Runtime.consoleAPICalled') log('console', m.params.type, m.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 300));
  if (m.method === 'Network.responseReceived' && /bolna/.test(m.params.response.url)) log('http', m.params.response.status, m.params.response.url.split('?')[0]); if (m.method === 'Network.webSocketCreated') log('ws', m.params.url.split('?')[0]); if (m.method === 'Network.webSocketClosed') log('ws closed'); };
const cmd = (method, params = {}) => new Promise(r => { wait[++n] = r; w.send(JSON.stringify({ id: n, method, params })) });
const js = async x => (await cmd('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true, userGesture: true }))?.result?.value;
await cmd('Runtime.enable'); await cmd('Network.enable'); await cmd('Page.enable'); await cmd('Page.navigate', { url }); await sleep(3000);
await js("document.getElementById('go').click()"); let seen = '', st = '';
while ((Date.now() - t0) / 1000 < +secs) { await sleep(400); const s = await js("document.getElementById('status').textContent"); if (s !== st) log('STATUS', st = s);
  const r = await js("typeof call!=='undefined'&&call?JSON.stringify(call.getTranscript().map(l=>l.role+': '+l.text)):'[]'"); if (r !== seen) { seen = r; log('T', JSON.parse(r).slice(-2).join(' || ')); } if (/ended|could not|other calls/.test(s)) break; }
log('run', await js("typeof call!=='undefined'&&call&&call.getRunId?call.getRunId():''")); c.kill(); await sleep(500); fs.rmSync(dir, { recursive: true, force: true }); process.exit(0);
