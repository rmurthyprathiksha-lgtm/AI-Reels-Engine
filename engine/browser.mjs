// Opens a bundled story in native Chrome, with the graphics chip if there is one. Shared by render, stills and cover.
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const m = createRequire(import.meta.url)('puppeteer-core'), P = m.default || m, types = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.wav': 'audio/wav' };
const SOFT = process.env.SOFT_GPU || process.platform !== 'win32';  // cloud machines have no graphics chip: draw on the processor
export async function serve(dir) {
  const root = path.resolve(dir), srv = http.createServer((q, r) => { const f = path.join(root, q.url === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
  await new Promise(r => srv.once('listening', r)); return { url: `http://127.0.0.1:${srv.address().port}/`, close: () => srv.close() };
}
export async function open(url) {
  const b = await P.launch({ executablePath: process.env.CHROME || (process.platform === 'win32' ? 'C:/Program Files/Google/Chrome/Application/chrome.exe' : '/usr/bin/google-chrome'), headless: true, args: ['--hide-scrollbars', '--mute-audio', ...(SOFT ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--use-angle=d3d11']), '--ignore-gpu-blocklist', '--force-color-profile=srgb'], defaultViewport: { width: 1080, height: 1920 } });
  const p = await b.newPage(), errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', c => c.type() === 'error' && !/favicon|404/.test(c.text()) && errs.push(c.text())); await p.goto(url);
  await p.waitForFunction('window.__filmReady || window.__filmError', { timeout: 60000 }).catch(e => { throw new Error(errs[0] || String(e)); }); const fe = await p.evaluate('window.__filmError'); if (fe) { await b.close(); throw new Error(fe); } return { b, p, errs };
}
