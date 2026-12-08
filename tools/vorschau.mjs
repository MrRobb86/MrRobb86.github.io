// Lokale Vorschau der statischen Website mit sauberen URLs wie auf IONOS (/seite -> /seite/index.html).
// Aufruf: node tools/vorschau.mjs [port]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..');
const port = Number(process.argv[2] || 8091);
const typen = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8', '.webp': 'image/webp' };
http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let datei = path.join(root, p);
  if (!datei.startsWith(root)) { res.writeHead(403); return res.end(); }
  if (fs.existsSync(path.join(datei, 'index.html'))) datei = path.join(datei, 'index.html');
  if (!fs.existsSync(datei) || fs.statSync(datei).isDirectory()) { res.writeHead(404, { 'Content-Type': typen['.html'] }); return res.end(fs.readFileSync(path.join(root, '404.html'))); }
  res.writeHead(200, { 'Content-Type': typen[path.extname(datei)] || 'application/octet-stream' });
  fs.createReadStream(datei).pipe(res);
}).listen(port, () => console.log(`Website-Vorschau: http://localhost:${port}`));
