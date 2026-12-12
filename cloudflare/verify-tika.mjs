import assert from 'node:assert/strict';
import fs from 'node:fs';

const origin = new URL(process.argv[2] || 'http://localhost:8791').origin;
const catalog = JSON.parse(fs.readFileSync('dist/tika/catalog.json', 'utf8'));
const secrets = JSON.parse(fs.readFileSync('cloudflare/.dev.vars.json', 'utf8'));
assert.equal(catalog.length, 9);
const paths = ['/', '/tika/index.html', '/tika/catalog.json'];
for (const book of catalog) {
  paths.push('/tika/' + book.reader, '/tika/' + book.original);
  for (const chapter of book.chapters) {
    const base = '/tika/' + book.key + '/';
    paths.push(base + chapter.reader, base + chapter.pali_reader,
               base + 'documents/' + chapter.reader.replace(/\.html$/, '.md'),
               base + 'documents/' + chapter.pali_reader.replace(/\.html$/, '.md'));
  }
}
const login = await fetch(origin + '/__auth/login', {
  method: 'POST', headers: {Origin: origin},
  body: new URLSearchParams({passcode: secrets.ACCESS_PASSCODE, next: '/tika/'}),
  redirect: 'manual',
});
assert.equal(login.status, 303);
const header = login.headers.get('set-cookie');
for (const flag of ['Secure', 'HttpOnly', 'SameSite=Lax']) assert.ok(header.includes(flag));
const cookie = header.split(';')[0];
let next = 0;
async function worker() {
  while (next < paths.length) {
    const path = paths[next++];
    const anonymous = await fetch(origin + path, {redirect: 'manual'});
    assert.equal(anonymous.status, 401, 'Anonymous: ' + path);
    assert.match(anonymous.headers.get('cache-control'), /no-store/);
    await anonymous.arrayBuffer();
    const signed = await fetch(origin + path, {headers: {Cookie: cookie}});
    assert.equal(signed.status, 200, 'Signed: ' + path);
    assert.match(signed.headers.get('cache-control'), /no-store/);
    const bytes = Buffer.from(await signed.arrayBuffer());
    assert.deepEqual(bytes, fs.readFileSync('dist' + (path === '/' ? '/index.html' : path)), path);
    if (path === '/' || path.endsWith('.html')) {
      const text = bytes.toString('utf8');
      for (const id of ['theme-choice', 'font-choice', 'accent-choice', 'appearance-reset']) {
        assert.ok(text.includes(`id="${id}"`), `${path}: ${id}`);
      }
    }
  }
}
await Promise.all(Array.from({length: 4}, worker));
console.log(`PASS Tika: ${paths.length} routes anonymous-locked and exact signed bytes; 9 full original Markdown, 9 book indexes, ${catalog.reduce((n, b) => n + b.chapters.length, 0)} paired Hindi/Pali texts with downloads; shared reading controls retained.`);
