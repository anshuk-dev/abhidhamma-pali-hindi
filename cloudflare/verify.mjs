import assert from "node:assert/strict";
import fs from "node:fs";

const origin = new URL(process.argv[2] || "http://localhost:8791").origin;
const secrets = JSON.parse(fs.readFileSync(new URL(".dev.vars.json", import.meta.url), "utf8"));
const catalog = JSON.parse(fs.readFileSync("atthakatha/catalog.json", "utf8"));
const collection = process.argv[3]
  ? catalog.collections.find(item => item.slug === process.argv[3])
  : catalog.collections[1];
assert.ok(collection?.chapters.length, "Choose a commentary collection with published Hindi texts");
const last = collection.chapters.at(-1);
const chapterPath = `/atthakatha/${collection.slug}/${last.file.replace(/\.md$/, ".html")}`;
const mdPath = `/atthakatha/${collection.slug}/documents/${last.file}`;
const css = fs.readdirSync("dist", {recursive: true}).find(path => path.endsWith(".css"));
const fontPaths = fs.readdirSync("theme/fonts").filter(name => name.endsWith(".ttf")).map(name => `/fonts/${name}`);
const bookPaths = ["01-dhammasangani", "02-vibhanga", "03-dhatukatha", "04-puggalapannatti", "05-kathavatthu", "06-yamaka", "07-patthana"].map(slug => `/books/${slug}/`);
for (const path of ["/", chapterPath, mdPath, ...fontPaths, "/atthakatha/catalog.json", `/${css.replaceAll("\\", "/")}`, ...bookPaths]) {
  const response = await fetch(origin + path, {redirect: "manual"});
  assert.equal(response.status, 401, `Anonymous access must be denied: ${path}`);
  assert.match(response.headers.get("cache-control"), /no-store/);
}
const post = (passcode, next = chapterPath) => fetch(origin + "/__auth/login", {
  method: "POST", headers: {Origin: origin},
  body: new URLSearchParams({passcode, next}), redirect: "manual"
});
const wrong = await post("incorrect-verification-code");
assert.equal(wrong.status, 401);assert.equal(wrong.headers.get("set-cookie"), null);
const login = await post(secrets.ACCESS_PASSCODE);
assert.equal(login.status, 303);assert.equal(login.headers.get("location"), chapterPath);
const setCookie = login.headers.get("set-cookie");
for (const value of ["Secure", "HttpOnly", "SameSite=Lax"]) assert.ok(setCookie.includes(value));
const cookie = setCookie.split(";")[0];
const get = path => fetch(origin + path, {headers: {Cookie: cookie}, redirect: "follow"});
for (const path of ["/", chapterPath, "/books/06-yamaka/10-Indriyayamakaṃ.html", ...bookPaths]) {
  const response = await get(path);assert.equal(response.status, 200, path);
  assert.match(response.headers.get("cache-control"), /no-store/);
  const html = await response.text();
  for (const id of ["theme-choice", "font-choice", "accent-choice", "appearance-reset"]) assert.ok(html.includes(`id="${id}"`), `${path}: appearance control ${id}`);
  for (const [id, expected] of [["theme-choice", 16], ["font-choice", 14], ["accent-choice", 5]]) {
    const options = html.match(new RegExp(`<select id="${id}">([\\s\\S]*?)</select>`))?.[1];
    assert.equal((options?.match(/<option /g) || []).length, expected, `${path}: ${id} choices`);
  }
}
const index = await get(`/atthakatha/${collection.slug}/`);
const devanagari = String(collection.chapters.length).replace(/\d/g, digit => "०१२३४५६७८९"[Number(digit)]);
assert.match(await index.text(), new RegExp(`${devanagari} पाठ`));
const document = await get(mdPath);
assert.equal(await document.text(), fs.readFileSync(`dist${mdPath}`, "utf8"));
const style = await get(`/${css.replaceAll("\\", "/")}`);assert.equal(style.status, 200);
for (const fontPath of fontPaths) {
  const font = await get(fontPath);assert.equal(font.status, 200);
  assert.deepEqual(Buffer.from(await font.arrayBuffer()), fs.readFileSync(`dist${fontPath}`));
}
const tampered = await fetch(origin + chapterPath, {headers: {Cookie: cookie + "tampered"}});
assert.equal(tampered.status, 401);
console.log(`PASS ${origin}: anonymous HTML/assets/fonts/Markdown/catalog/all 7 books locked; wrong passcode rejected; signed login, all 7 books with 16 themes / 14 fonts / 5 accents, ${collection.chapters.length}-text commentary index, exact Markdown, CSS and all ${fontPaths.length} font files verified; tampered cookie rejected.`);
