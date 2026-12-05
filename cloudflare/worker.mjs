const COOKIE = "__Host-abhidhamma_session";
const TTL = 7 * 24 * 60 * 60;
const encoder = new TextEncoder();

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}

function safeNext(value, origin) {
  if (typeof value !== "string" || !value.startsWith("/") ||
      value.startsWith("//") || /[\\\r\n]/.test(value)) return "/";
  const parsed = new URL(value, origin);
  if (parsed.origin !== origin || parsed.pathname.startsWith("/__auth/")) return "/";
  return parsed.pathname + parsed.search;
}

function protect(response) {
  const headers = new Headers(response.headers);
  headers.set("Cache-Control", "private, no-store");
  headers.set("X-Content-Type-Options", "nosniff");
  headers.set("X-Frame-Options", "DENY");
  headers.set("Referrer-Policy", "same-origin");
  headers.set("X-Robots-Tag", "noindex, nofollow, noarchive");
  return new Response(response.body, {
    status: response.status, statusText: response.statusText, headers
  });
}

function loginPage(next, error = "", status = 401) {
  const body = `<!doctype html><html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>प्रवेश · अभिधम्म हिंदी ग्रंथालय</title><style>
*{box-sizing:border-box}body{margin:0;background:#fffdf5;color:#262923;font:18px/1.65 system-ui,-apple-system,"Noto Sans Devanagari",sans-serif;min-height:100svh;display:grid;place-items:center;padding:24px}
main{width:min(100%,440px)}.eyebrow{color:#44636a;font-size:1rem}h1{font-family:serif;font-size:2rem;line-height:1.35;margin:.65rem 0 1rem}p{margin:.5rem 0 1.5rem}label{display:block;font-weight:600;margin:1.5rem 0 .5rem}input,button{width:100%;font:inherit;border-radius:8px;padding:.8rem 1rem}input{border:1px solid #727a75;background:white}input:focus-visible,button:focus-visible{outline:3px solid #dfb76a;outline-offset:3px}button{margin-top:1rem;border:0;background:#285b69;color:white;cursor:pointer}.error{color:#9f271c;margin:.5rem 0;font-size:1rem}.note{margin-top:1.5rem;font-size:.9rem;color:#58615b}</style></head>
<body><main><div class="eyebrow">निजी अध्ययन संग्रह</div><h1>अभिधम्म हिंदी ग्रंथालय</h1><p>सात मूल ग्रंथ और अट्ठकथा के तैयार हिंदी पाठ पढ़ने के लिए अपना पासकोड डालें।</p>
<form action="/__auth/login" method="post"><input type="hidden" name="next" value="${escapeHTML(next)}"><label for="passcode">पासकोड</label><input id="passcode" name="passcode" type="password" inputmode="numeric" autocomplete="current-password" maxlength="64" required autofocus aria-describedby="login-error"><div class="error" id="login-error" role="alert">${escapeHTML(error)}</div><button type="submit">ग्रंथालय खोलें</button></form><p class="note">इस ब्राउज़र में प्रवेश सात दिन तक बना रहेगा।</p></main></body></html>`;
  return protect(new Response(body, {status, headers: {
    "Content-Type": "text/html; charset=utf-8",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
  }}));
}

function toBase64URL(bytes) {
  return btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function fromBase64URL(value) {
  if (!/^[A-Za-z0-9_-]+$/.test(value)) throw new Error("Invalid signature");
  const normal = value.replace(/-/g, "+").replace(/_/g, "/");
  return Uint8Array.from(atob(normal), ch => ch.charCodeAt(0));
}

async function keyFor(env) {
  return crypto.subtle.importKey("raw", encoder.encode(env.AUTH_COOKIE_SECRET),
    {name: "HMAC", hash: "SHA-256"}, false, ["sign", "verify"]);
}

async function tokenFor(env) {
  const nonce = toBase64URL(crypto.getRandomValues(new Uint8Array(16)));
  const payload = `v1.${Math.floor(Date.now() / 1000) + TTL}.${nonce}`;
  const signature = await crypto.subtle.sign("HMAC", await keyFor(env),
    encoder.encode(`${payload}:${env.ACCESS_PASSCODE}`));
  return `${payload}.${toBase64URL(new Uint8Array(signature))}`;
}

async function authenticated(request, env) {
  const cookie = (request.headers.get("Cookie") || "").split(";")
    .map(part => part.trim()).find(part => part.startsWith(`${COOKIE}=`));
  if (!cookie) return false;
  const value = cookie.slice(COOKIE.length + 1);
  const parts = value.split(".");
  if (parts.length !== 4 || parts[0] !== "v1" || !/^\d+$/.test(parts[1]) ||
      Number(parts[1]) <= Date.now() / 1000 || !/^[A-Za-z0-9_-]{22}$/.test(parts[2])) return false;
  try {
    return await crypto.subtle.verify("HMAC", await keyFor(env),
      fromBase64URL(parts[3]), encoder.encode(`${parts.slice(0, 3).join(".")}:${env.ACCESS_PASSCODE}`));
  } catch { return false; }
}

async function correctPasscode(provided, expected) {
  const digest = value => crypto.subtle.digest("SHA-256", encoder.encode(value));
  const [left, right] = await Promise.all([digest(provided), digest(expected)]);
  const a = new Uint8Array(left), b = new Uint8Array(right);
  let different = 0;
  for (let i = 0; i < a.length; i++) different |= a[i] ^ b[i];
  return different === 0;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.protocol !== "https:" && !["localhost", "127.0.0.1"].includes(url.hostname)) {
      url.protocol = "https:";
      return new Response(null, {status: 308, headers: {Location: url.toString()}});
    }
    if (!env.ACCESS_PASSCODE || !env.AUTH_COOKIE_SECRET || !env.ASSETS) {
      return protect(new Response("ग्रंथालय की प्रवेश-व्यवस्था तैयार की जा रही है।", {
        status: 503, headers: {"Content-Type": "text/plain; charset=utf-8"}
      }));
    }
    if (url.pathname === "/__auth/login" && request.method === "POST") {
      if (request.headers.get("Origin") !== url.origin) {
        return protect(new Response("Forbidden", {status: 403}));
      }
      if (env.LOGIN_LIMITER) {
        const {success} = await env.LOGIN_LIMITER.limit({key: `abhidhamma:login:${request.headers.get("CF-Connecting-IP") || "local"}`});
        if (!success) {
          const response = loginPage("/", "बहुत बार कोशिश हुई है। एक मिनट बाद फिर प्रयास करें।", 429);
          response.headers.set("Retry-After", "60");
          return response;
        }
      }
      if (Number(request.headers.get("Content-Length")) > 2048) {
        return protect(new Response("Request too large", {status: 413}));
      }
      const raw = await request.text();
      if (raw.length > 2048) return protect(new Response("Request too large", {status: 413}));
      const form = new URLSearchParams(raw);
      const next = safeNext(form.get("next"), url.origin);
      const provided = form.get("passcode") || "";
      if (provided.length > 64 || !(await correctPasscode(provided, env.ACCESS_PASSCODE))) {
        return loginPage(next, "पासकोड सही नहीं है। फिर से डालें।");
      }
      return protect(new Response(null, {status: 303, headers: {
        "Location": next,
        "Set-Cookie": `${COOKIE}=${await tokenFor(env)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${TTL}`
      }}));
    }
    if (url.pathname === "/__auth/logout" && request.method === "POST") {
      if (request.headers.get("Origin") !== url.origin) return protect(new Response("Forbidden", {status: 403}));
      return protect(new Response(null, {status: 303, headers: {
        "Location": "/", "Set-Cookie": `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`
      }}));
    }
    if (!(await authenticated(request, env))) {
      return loginPage(safeNext(url.pathname + url.search, url.origin));
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return protect(new Response("Method not allowed", {status: 405, headers: {Allow: "GET, HEAD"}}));
    }
    const response = protect(await env.ASSETS.fetch(request));
    if (request.method === "HEAD") return new Response(null, {status: response.status, headers: response.headers});
    return response;
  }
};
