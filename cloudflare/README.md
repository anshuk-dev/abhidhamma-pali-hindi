# Cloudflare पर पासकोड-सुरक्षित ग्रंथालय

लाइव URL: https://abhidhamma-hindi-library.anshu-airesearch.workers.dev/

पहली सफल deployment: `561dc378-4f1c-4ea6-8587-3768ed99f23b`। इसमें सातों मूल ग्रंथ, पूरी अट्ठसालिनी के २५० पाठ और सम्मोहविनोदनी के १५८ पाठ हैं।

५ दिसम्बर २०२६ के स्पष्ट उपयोगकर्ता निर्देश से यह अतिरिक्त प्रकाशन अधिकृत है। निजी GitHub और पुरानी ChatGPT Site सुरक्षित रहेंगी। Cloudflare Worker उसी तैयार `dist/` को प्रकाशित करता है।

हर asset से पहले Worker चलता है: `assets.run_worker_first: true`। HTML, पाली स्रोत और Markdown डाउनलोड सभी सर्वर की प्रवेश-जाँच से गुजरते हैं। पासकोड और सत्र की signing key Cloudflare secrets हैं; वे HTML, JavaScript bundle और Git में नहीं रखे जाते। सत्र सात दिन का signed, Secure, HttpOnly cookie है। पासकोड बदलने पर पुराने सत्र अमान्य होते हैं। लॉगिन के लिए प्रति IP लगभग १० प्रयास/मिनट का Cloudflare rate limit है; यह प्रत्येक Cloudflare location पर लागू होता है।

## आगे अपडेट करना

Repository root से मौजूदा build और जाँच करें:

```sh
.venv/bin/python scripts/build_library.py
.venv/bin/python scripts/build_library.py --check
node --test cloudflare/worker.test.mjs
npm exec --yes --package=wrangler@4.171.0 -- wrangler deploy --config cloudflare/wrangler.jsonc --keep-vars
```

पहली deployment में ignored `cloudflare/.dev.vars.json` के secrets `--secrets-file cloudflare/.dev.vars.json` से भेजे गए हैं। उसे Git में न जोड़ें। Cloudflare में `ACCESS_PASSCODE` और `AUTH_COOKIE_SECRET` मौजूद रहने पर नियमित update के लिए secrets file आवश्यक नहीं है। स्थानीय secret file के खो जाने पर उसे खाली मानकर नए secrets अपने आप न बनाएँ; इससे उपयोगकर्ता के प्रवेश की स्थिति बदल जाएगी।

स्थानीय परीक्षण:

```sh
npm exec --yes --package=wrangler@4.171.0 -- wrangler dev --config cloudflare/wrangler.jsonc --local
```

`/__auth/logout` पर same-origin POST सत्र cookie हटाता है। लाइव URL, Git SHA और Cloudflare version checkpoint में रखें। कोई paid upgrade, नया domain, cron या public GitHub Pages इस workflow का हिस्सा नहीं है।
