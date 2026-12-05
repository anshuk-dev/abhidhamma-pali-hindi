import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.mjs";
import fs from "node:fs";

const origin = "https://library.example";
const sample = "/atthakatha/02-sammohavinodani/documents/158-Anuppanna-asamudacara-satta-udaharana.md";
function environment() {
  let calls = 0;
  return {
    ACCESS_PASSCODE: "test-passcode-only",
    AUTH_COOKIE_SECRET: "test-secret-that-is-not-used-in-production",
    LOGIN_LIMITER: {async limit() { return {success: true}; }},
    ASSETS: {async fetch(req) { calls++; return new Response(`protected:${new URL(req.url).pathname}`); }},
    calls: () => calls
  };
}
const request = (path, init) => new Request(origin + path, init);
test("deployment runs authentication before all static assets and disables preview URLs", () => {
  const config = JSON.parse(fs.readFileSync(new URL("wrangler.jsonc", import.meta.url), "utf8"));
  assert.equal(config.assets.run_worker_first, true);
  assert.equal(config.assets.binding, "ASSETS");
  assert.equal(config.preview_urls, false);
  assert.equal(config.vars?.ACCESS_PASSCODE, undefined);
});
async function login(env, next = sample, extra = {}) {
  return worker.fetch(request("/__auth/login", {method: "POST", headers: {Origin: origin, ...extra},
    body: new URLSearchParams({passcode: env.ACCESS_PASSCODE, next})}), env);
}
test("missing secrets fail closed before asset access", async () => {
  const env = environment();delete env.ACCESS_PASSCODE;
  assert.equal((await worker.fetch(request(sample), env)).status, 503);assert.equal(env.calls(), 0);
});
test("HTML, CSS, sources, downloads and HEAD are all locked without a valid cookie", async () => {
  const env = environment();
  for (const path of ["/", "/assets/reader.js", "/atthakatha/catalog.json", sample, "/books/06-yamaka/10-Indriyayamakaṃ.html"]) {
    for (const method of ["GET", "HEAD"]) {
      const r = await worker.fetch(request(path, {method}), env);
      assert.equal(r.status, 401);assert.match(r.headers.get("Cache-Control"), /no-store/);
      assert.doesNotMatch(await r.text(), /test-passcode-only|protected:/);
    }
  }
  assert.equal(env.calls(), 0);
});
test("incorrect passcode and cross-origin POST do not issue a session", async () => {
  const env = environment();
  const bad = await worker.fetch(request("/__auth/login", {method:"POST",headers:{Origin:origin},body:"passcode=wrong"}),env);
  assert.equal(bad.status,401);assert.equal(bad.headers.get("Set-Cookie"),null);
  assert.equal((await login(env,sample,{Origin:"https://other.example"})).status,403);
  assert.equal(env.calls(),0);
});
test("valid passcode signs a secure session and returns to the requested chapter", async () => {
  const env = environment(); const r = await login(env);
  assert.equal(r.status,303); assert.equal(r.headers.get("Location"),sample);
  const set = r.headers.get("Set-Cookie");
  for (const flag of ["HttpOnly", "Secure", "SameSite=Lax", "Path=/"]) assert.ok(set.includes(flag));
  assert.ok(!set.includes(env.ACCESS_PASSCODE));
  const result = await worker.fetch(request(sample,{headers:{Cookie:set.split(";")[0]}}),env);
  assert.equal(result.status,200);assert.equal(await result.text(),`protected:${sample}`);assert.equal(env.calls(),1);
});
test("tampering, expiry, random cookies and passcode rotation cannot unlock assets", async () => {
  const env = environment();const r=await login(env);const cookie=r.headers.get("Set-Cookie").split(";")[0];
  for (const bad of [cookie+"x",cookie.replace(/v1\.\d+/,"v1.1"),"__Host-abhidhamma_session=anything"]) {
    assert.equal((await worker.fetch(request(sample,{headers:{Cookie:bad}}),env)).status,401);
  }
  env.ACCESS_PASSCODE="rotated-test-passcode";
  assert.equal((await worker.fetch(request(sample,{headers:{Cookie:cookie}}),env)).status,401);assert.equal(env.calls(),0);
});
test("return paths cannot redirect to another host or inject HTML", async () => {
  const env=environment();
  for(const value of ["https://other.example","//other.example","/\\other.example","/__auth/login","/\r\nLocation: evil"]) {
    assert.equal((await login(env,value)).headers.get("Location"),"/");
  }
  const r=await worker.fetch(request('/?q=%22%3E%3Cscript%3E'),env);
  const body=await r.text();assert.doesNotMatch(body,/<script>/);
});
test("rate-limited login is rejected and logout clears the browser session", async () => {
  const env=environment();env.LOGIN_LIMITER={async limit(){return {success:false};}};
  const r=await login(env);assert.equal(r.status,429);assert.equal(r.headers.get("Retry-After"),"60");
  const logout=await worker.fetch(request("/__auth/logout",{method:"POST",headers:{Origin:origin}}),env);
  assert.equal(logout.status,303);assert.match(logout.headers.get("Set-Cookie"),/Max-Age=0/);assert.equal(env.calls(),0);
});
test("HTTP redirects to HTTPS without showing the login form",async()=>{
  const r=await worker.fetch(new Request("http://library.example/"),environment());
  assert.equal(r.status,308);assert.equal(r.headers.get("Location"),origin+"/");
});
