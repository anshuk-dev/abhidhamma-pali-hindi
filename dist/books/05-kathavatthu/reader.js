/* अभिधम्म हिंदी ग्रंथालय: shared behaviour for the library home and all seven readers.
   <html data-book> names the book (it is also the prefix of older per-book storage keys);
   <html data-page> is home, index, reading or pali. */
(() => {
  'use strict';
  const root = document.documentElement;
  const book = root.dataset.book || 'library';
  const kind = root.dataset.page || '';
  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, String(value)); } catch { /* Reading works without storage. */ } };
  const digits = value => value.replace(/[०-९]/g, digit => String(digit.charCodeAt(0) - 0x0966));
  const devanagari = value => digits(String(value));
  const smooth = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
  const page = location.pathname.split('/').pop();
  const quickTheme = document.getElementById('quick-theme');
  const quickView = document.getElementById('quick-view');
  const syncQuickTheme = () => {
    const dark = root.dataset.colorMode === 'dark';
    if (quickTheme) { quickTheme.textContent = dark ? 'उजला' : 'रात'; quickTheme.setAttribute('aria-pressed', String(dark)); quickTheme.setAttribute('aria-label', dark ? 'उजली थीम चालू करें' : 'रात की थीम चालू करें'); }
  };
  quickTheme?.addEventListener('click', () => {
    const next = root.dataset.colorMode === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    save('abhidhamma-theme', next);
    document.getElementById('theme-choice').value = next;
    document.getElementById('theme-choice').dispatchEvent(new Event('change'));
    syncQuickTheme();
  });
  document.getElementById('quick-dec')?.addEventListener('click', () => document.getElementById('font-dec')?.click());
  document.getElementById('quick-inc')?.addEventListener('click', () => document.getElementById('font-inc')?.click());
  if (quickView) {
    const storedView = read('abhidhamma-reading-view');
    quickView.value = ['both','hindi','pali'].includes(storedView) ? storedView : 'both';
    root.dataset.readingView = quickView.value;
    quickView.addEventListener('change', () => { root.dataset.readingView = quickView.value; save('abhidhamma-reading-view', quickView.value); });
  }
  const shelf = document.querySelector('.library-shelf');
  if (shelf && matchMedia('(max-width: 1000px)').matches) shelf.open = false;
  // Tipitaka.app-style contents tree for the seven mula books. Data mirrors
  // dist/books/*/catalog.json (Dhammasangani matika anchors included); the
  // static shelf links stay as the no-JS fallback and are replaced here.
  const contentsTree = [{"name": "धम्मसङ्गणीपाळि", "href": "books/01-dhammasangani/index.html", "children": [{"name": "मातिका", "href": "books/01-dhammasangani/02-Mātikā.html", "children": [{"name": "1. तिकमातिका", "href": "books/01-dhammasangani/02-Mātikā.html#section-3"}, {"name": "2. दुकमातिका", "href": "books/01-dhammasangani/02-Mātikā.html#section-4", "children": [{"name": "हेतुगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-5"}, {"name": "चूळन्तरदुक", "href": "books/01-dhammasangani/02-Mātikā.html#section-6"}, {"name": "आसवगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-7"}, {"name": "संयोजनगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-8"}, {"name": "गन्थगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-9"}, {"name": "ओघगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-10"}, {"name": "योगगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-11"}, {"name": "नीवरणगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-12"}, {"name": "परामासगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-13"}, {"name": "महन्तरदुक", "href": "books/01-dhammasangani/02-Mātikā.html#section-14"}, {"name": "उपादानगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-15"}, {"name": "किलेसगोच्छक", "href": "books/01-dhammasangani/02-Mātikā.html#section-16"}, {"name": "पिट्ठिदुक", "href": "books/01-dhammasangani/02-Mātikā.html#section-17"}]}, {"name": "3. सुत्तन्तिक दुकमातिका", "href": "books/01-dhammasangani/02-Mātikā.html#section-18"}]}, {"name": "1. चित्तुप्पादकण्ड", "href": "books/01-dhammasangani/01-Cittuppādakaṇḍaṃ.html"}, {"name": "2. रूपकण्ड", "href": "books/01-dhammasangani/02-Rūpakaṇḍaṃ.html"}, {"name": "3. निक्खेपकण्ड", "href": "books/01-dhammasangani/03-Nikkhepakaṇḍaṃ.html"}, {"name": "4. अट्ठकथाकण्ड", "href": "books/01-dhammasangani/04-Aṭṭhakathākaṇḍaṃ.html"}]}, {"name": "विभङ्गपाळि", "href": "books/02-vibhanga/index.html", "children": [{"name": "1. खन्धविभङ्गो", "href": "books/02-vibhanga/01-Khandhavibhaṅgo.html"}, {"name": "2. आयतनविभङ्गो", "href": "books/02-vibhanga/02-Āyatanavibhaṅgo.html"}, {"name": "3. धातुविभङ्गो", "href": "books/02-vibhanga/03-Dhātuvibhaṅgo.html"}, {"name": "4. सच्चविभङ्गो", "href": "books/02-vibhanga/04-Saccavibhaṅgo.html"}, {"name": "5. इन्द्रियविभङ्गो", "href": "books/02-vibhanga/05-Indriyavibhaṅgo.html"}, {"name": "6. पटिच्चसमुप्पादविभङ्गो", "href": "books/02-vibhanga/06-Paṭiccasamuppādavibhaṅgo.html"}, {"name": "7. सतिपट्ठानविभङ्गो", "href": "books/02-vibhanga/07-Satipaṭṭhānavibhaṅgo.html"}, {"name": "8. सम्मप्पधानविभङ्गो", "href": "books/02-vibhanga/08-Sammappadhānavibhaṅgo.html"}, {"name": "9. इद्धिपादविभङ्गो", "href": "books/02-vibhanga/09-Iddhipādavibhaṅgo.html"}, {"name": "10. बोज्झङ्गविभङ्गो", "href": "books/02-vibhanga/10-Bojjhaṅgavibhaṅgo.html"}, {"name": "11. मग्गङ्गविभङ्गो", "href": "books/02-vibhanga/11-Maggaṅgavibhaṅgo.html"}, {"name": "12. झानविभङ्गो", "href": "books/02-vibhanga/12-Jhānavibhaṅgo.html"}, {"name": "13. अप्पमञ्ञाविभङ्गो", "href": "books/02-vibhanga/13-Appamaññāvibhaṅgo.html"}, {"name": "14. सिक्खापदविभङ्गो", "href": "books/02-vibhanga/14-Sikkhāpadavibhaṅgo.html"}, {"name": "15. पटिसम्भिदाविभङ्गो", "href": "books/02-vibhanga/15-Paṭisambhidāvibhaṅgo.html"}, {"name": "16. ञाणविभङ्गो", "href": "books/02-vibhanga/16-Ñāṇavibhaṅgo.html"}, {"name": "17. खुद्दकवत्थुविभङ्गो", "href": "books/02-vibhanga/17-Khuddakavatthuvibhaṅgo.html"}, {"name": "18. धम्महदयविभङ्गो", "href": "books/02-vibhanga/18-Dhammahadayavibhaṅgo.html"}]}, {"name": "धातुकथापाळि", "href": "books/03-dhatukatha/index.html", "children": [{"name": "उद्देस", "href": "books/03-dhatukatha/01-Uddeso.html"}, {"name": "1. पठमनय", "href": "books/03-dhatukatha/01-Paṭhamanayo.html"}, {"name": "2. दुतियनय", "href": "books/03-dhatukatha/02-Dutiyanayo.html"}, {"name": "3. ततियनय", "href": "books/03-dhatukatha/03-Tatiyanayo.html"}, {"name": "4. चतुत्थनय", "href": "books/03-dhatukatha/04-Catutthanayo.html"}, {"name": "5. पञ्चमनय", "href": "books/03-dhatukatha/05-Pañcamanayo.html"}, {"name": "6. छट्ठनय", "href": "books/03-dhatukatha/06-Chaṭṭhanayo.html"}, {"name": "7. सत्तमनय", "href": "books/03-dhatukatha/07-Sattamanayo.html"}, {"name": "8. अट्ठमनय", "href": "books/03-dhatukatha/08-Aṭṭhamanayo.html"}, {"name": "9. नवमनय", "href": "books/03-dhatukatha/09-Navamanayo.html"}, {"name": "10. दसमनय", "href": "books/03-dhatukatha/10-Dasamanayo.html"}, {"name": "11. एकादसमनय", "href": "books/03-dhatukatha/11-Ekādasamanayo.html"}, {"name": "12. द्वादसमनय", "href": "books/03-dhatukatha/12-Dvādasamanayo.html"}, {"name": "13. तेरसमनय", "href": "books/03-dhatukatha/13-Terasamanayo.html"}, {"name": "14. चुद्दसमनय", "href": "books/03-dhatukatha/14-Cuddasamanayo.html"}]}, {"name": "पुग्गलपञ्ञत्तिपाळि", "href": "books/04-puggalapannatti/index.html", "children": [{"name": "मातिका", "href": "books/04-puggalapannatti/01-Mātikā.html"}, {"name": "निर्देश", "href": "books/04-puggalapannatti/02-Niddeso.html"}]}, {"name": "कथावत्थुपाळि", "href": "books/05-kathavatthu/index.html", "children": [{"name": "1. पुग्गलकथा", "href": "books/05-kathavatthu/01-Puggalakathā.html"}, {"name": "2. परिहानिकथा", "href": "books/05-kathavatthu/02-Parihānikathā.html"}, {"name": "3. ब्रह्मचरियकथा", "href": "books/05-kathavatthu/03-Brahmacariyakathā.html"}, {"name": "4. जहतिकथा", "href": "books/05-kathavatthu/04-Jahatikathā.html"}, {"name": "5. सब्बमत्थीतिकथा", "href": "books/05-kathavatthu/05-Sabbamatthītikathā.html"}, {"name": "6. अतीतक्खन्धादिकथा", "href": "books/05-kathavatthu/06-Atītakkhandhādikathā.html"}, {"name": "7. एकच्चं अत्थीतिकथा", "href": "books/05-kathavatthu/07-Ekaccaṃ atthītikathā.html"}, {"name": "8. सतिपट्ठानकथा", "href": "books/05-kathavatthu/08-Satipaṭṭhānakathā.html"}, {"name": "9. हेवत्थिकथा", "href": "books/05-kathavatthu/09-Hevatthikathā.html"}, {"name": "2. दुतियवग्गो", "href": "books/05-kathavatthu/02-Dutiyavaggo.html"}, {"name": "3. ततियवग्गो", "href": "books/05-kathavatthu/03-Tatiyavaggo.html"}, {"name": "4. चतुत्थवग्गो", "href": "books/05-kathavatthu/04-Catutthavaggo.html"}, {"name": "5. पञ्चमवग्गो", "href": "books/05-kathavatthu/05-Pañcamavaggo.html"}, {"name": "6. छट्ठवग्गो", "href": "books/05-kathavatthu/06-Chaṭṭhavaggo.html"}, {"name": "7. सत्तमवग्गो", "href": "books/05-kathavatthu/07-Sattamavaggo.html"}, {"name": "8. अट्ठमवग्गो", "href": "books/05-kathavatthu/08-Aṭṭhamavaggo.html"}, {"name": "9. नवमवग्गो", "href": "books/05-kathavatthu/09-Navamavaggo.html"}, {"name": "10. दसमवग्गो", "href": "books/05-kathavatthu/10-Dasamavaggo.html"}, {"name": "11. एकादसमवग्गो", "href": "books/05-kathavatthu/11-Ekādasamavaggo.html"}, {"name": "12. द्वादसमवग्गो", "href": "books/05-kathavatthu/12-Dvādasamavaggo.html"}, {"name": "13. तेरसमवग्गो", "href": "books/05-kathavatthu/13-Terasamavaggo.html"}, {"name": "14. चुद्दसमवग्गो", "href": "books/05-kathavatthu/14-Cuddasamavaggo.html"}, {"name": "15. पन्नरसमवग्गो", "href": "books/05-kathavatthu/15-Pannarasamavaggo.html"}, {"name": "16. सोळसमवग्गो", "href": "books/05-kathavatthu/16-Soḷasamavaggo.html"}, {"name": "17. सत्तरसमवग्गो", "href": "books/05-kathavatthu/17-Sattarasamavaggo.html"}, {"name": "18. अट्ठारसमवग्गो", "href": "books/05-kathavatthu/18-Aṭṭhārasamavaggo.html"}, {"name": "19. एकूनवीसतिमवग्गो", "href": "books/05-kathavatthu/19-Ekūnavīsatimavaggo.html"}, {"name": "20. वीसतिमवग्गो", "href": "books/05-kathavatthu/20-Vīsatimavaggo.html"}, {"name": "21. एकवीसतिमवग्गो", "href": "books/05-kathavatthu/21-Ekavīsatimavaggo.html"}, {"name": "22. बावीसतिमवग्गो", "href": "books/05-kathavatthu/22-Bāvīsatimavaggo.html"}, {"name": "23. तेवीसतिमवग्गो", "href": "books/05-kathavatthu/23-Tevīsatimavaggo.html"}]}, {"name": "यमकपाळि", "href": "books/06-yamaka/index.html", "children": [{"name": "1. मूलयमक", "href": "books/06-yamaka/01-Mūlayamakaṃ.html"}, {"name": "2. खन्धयमक", "href": "books/06-yamaka/02-Khandhayamakaṃ.html"}, {"name": "3. आयतनयमक", "href": "books/06-yamaka/03-Āyatanayamakaṃ.html"}, {"name": "4. धातुयमक", "href": "books/06-yamaka/04-Dhātuyamakaṃ.html"}, {"name": "5. सच्चयमक", "href": "books/06-yamaka/05-Saccayamakaṃ.html"}, {"name": "6. सङ्खारयमक", "href": "books/06-yamaka/06-Saṅkhārayamakaṃ.html"}, {"name": "7. अनुसययमक", "href": "books/06-yamaka/07-Anusayayamakaṃ.html"}, {"name": "8. चित्तयमक", "href": "books/06-yamaka/08-Cittayamakaṃ.html"}, {"name": "9. धम्मयमक", "href": "books/06-yamaka/09-Dhammayamakaṃ.html"}, {"name": "10. इन्द्रिययमक", "href": "books/06-yamaka/10-Indriyayamakaṃ.html"}]}, {"name": "पट्ठानपाळि", "href": "books/07-patthana/index.html", "children": [{"name": "प्रत्ययों की सूची", "href": "books/07-patthana/01-(1) paccayuddeso.html"}, {"name": "प्रत्ययों का निर्देश", "href": "books/07-patthana/02-(2) paccayaniddeso.html"}, {"name": "प्रश्न-वार", "href": "books/07-patthana/03-Pucchāvāro.html"}, {"name": "कुशल-तिक", "href": "books/07-patthana/01-Kusalattikaṃ.html"}, {"name": "वेदना-तिक", "href": "books/07-patthana/02-Vedanāttikaṃ.html"}, {"name": "कर्मफल-तिक", "href": "books/07-patthana/03-Vipākattikaṃ.html"}, {"name": "कर्म से ग्रहण किए धर्मों का तिक", "href": "books/07-patthana/04-Upādinnattikaṃ.html"}, {"name": "संक्लिष्ट-तिक", "href": "books/07-patthana/05-Saṃkiliṭṭhattikaṃ.html"}, {"name": "वितर्क-तिक", "href": "books/07-patthana/06-Vitakkattikaṃ.html"}, {"name": "प्रीति-तिक", "href": "books/07-patthana/07-Pītittikaṃ.html"}, {"name": "दर्शन से त्याज्य धर्मों का तिक", "href": "books/07-patthana/08-Dassanenapahātabbattikaṃ.html"}, {"name": "त्याज्य मूलों का तिक", "href": "books/07-patthana/09-Dassanenapahātabbahetukattikaṃ.html"}, {"name": "संचयगामी तिक", "href": "books/07-patthana/10-Ācayagāmittikaṃ.html"}, {"name": "शैक्ष-तिक", "href": "books/07-patthana/11-Sekkhattikaṃ.html"}, {"name": "परित्त-तिक", "href": "books/07-patthana/12-Parittattikaṃ.html"}, {"name": "परित्त-आलम्बन-तिक", "href": "books/07-patthana/13-Parittārammaṇattikaṃ.html"}, {"name": "हीन-तिक", "href": "books/07-patthana/14-Hīnattikaṃ.html"}, {"name": "मिथ्यात्व-नियत-तिक", "href": "books/07-patthana/15-Micchattaniyatattikaṃ.html"}, {"name": "मार्ग-आलम्बन-तिक", "href": "books/07-patthana/16-Maggārammaṇattikaṃ.html"}, {"name": "उत्पन्न-तिक", "href": "books/07-patthana/17-Uppannattikaṃ.html"}, {"name": "अतीत-तिक", "href": "books/07-patthana/18-Atītattikaṃ.html"}, {"name": "अतीत-आलम्बन-तिक", "href": "books/07-patthana/19-Atītārammaṇattikaṃ.html"}, {"name": "आन्तरिक-बाहरी धर्मों का तिक", "href": "books/07-patthana/20-Ajjhattattikaṃ.html"}, {"name": "आन्तरिक-बाहरी आलम्बनों का तिक", "href": "books/07-patthana/21-Ajjhattārammaṇattikaṃ.html"}, {"name": "दृश्यता और प्रतिघात का तिक", "href": "books/07-patthana/22-Sanidassanasappaṭighattikaṃ.html"}, {"name": "मानसिक मूलों का समूह", "href": "books/07-patthana/01-Hetugocchakaṃ.html"}, {"name": "चूलान्तर-द्विक", "href": "books/07-patthana/02-Cūḷantaradukaṃ.html"}, {"name": "आसव-समूह", "href": "books/07-patthana/03-Āsavagocchakaṃ.html"}, {"name": "संयोजन-समूह", "href": "books/07-patthana/04-Saññojanagocchakaṃ.html"}, {"name": "ग्रन्थ-समूह", "href": "books/07-patthana/05-Ganthagocchakaṃ.html"}, {"name": "ओघ और योग के समूह", "href": "books/07-patthana/31-Oghayogagocchakaṃ.html"}, {"name": "नीवरण-समूह", "href": "books/07-patthana/08-Nīvaraṇagocchakaṃ.html"}, {"name": "परामास-समूह", "href": "books/07-patthana/09-Parāmāsagocchakaṃ.html"}, {"name": "महान्तर-द्विक", "href": "books/07-patthana/10-Mahantaradukaṃ.html"}, {"name": "उपादान-समूह", "href": "books/07-patthana/11-Upādānagocchakaṃ.html"}, {"name": "क्लेश-समूह", "href": "books/07-patthana/12-Kilesagocchakaṃ.html"}, {"name": "मानसिक मूलों के द्विक के साथ त्रिकों के संयुक्त संबंध", "href": "books/07-patthana/37-1-1 hetuduka-kusalattikaṃ.html"}, {"name": "मानसिक मूलों से संयुक्त धर्मों के द्विक और कुशल त्रिक", "href": "books/07-patthana/38-Sahetukaduka-kusalattikaṃ.html"}, {"name": "शर्तों से उत्पन्न धर्म आदि के द्विक और कुशल त्रिक", "href": "books/07-patthana/39-Sappaccayaduka-kusalattikaṃ.html"}, {"name": "आसव-संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/40-Āsavaduka-kusalattikaṃ.html"}, {"name": "संयोजन-संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/41-Saññojanaduka-kusalattikaṃ.html"}, {"name": "ग्रन्थि-संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/42-Ganthaduka-kusalattikaṃ.html"}, {"name": "नीवरण-संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/43-Nīvaraṇaduka-kusalattikaṃ.html"}, {"name": "मिथ्यादृष्टि की पकड़ से संबंधित द्विक और कुशल त्रिक", "href": "books/07-patthana/44-Parāmāsaduka-kusalattikaṃ.html"}, {"name": "आलम्बन, चित्त और रूप संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/45-Sārammaṇaduka-kusalattikaṃ.html"}, {"name": "उपादान-संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/46-Upādānaduka-kusalattikaṃ.html"}, {"name": "क्लेश-संबंधी द्विक और कुशल त्रिक", "href": "books/07-patthana/47-Kilesaduka-kusalattikaṃ.html"}, {"name": "मार्ग, मानसिक अंग और भूमियों के द्विक तथा कुशल त्रिक", "href": "books/07-patthana/48-Dassanenapahātabbaduka-kusalattikaṃ.html"}, {"name": "क्लेशजनित संघर्ष का द्विक और वेदना आदि त्रिक", "href": "books/07-patthana/49-Saraṇaduka-vedanāttikaṃ.html"}, {"name": "कुशल आदि त्रिक और हेतु-समूह के द्विक", "href": "books/07-patthana/50-Kusalattika-hetudukaṃ.html"}, {"name": "कुशल-तिक तथा चूलान्तर-द्विक", "href": "books/07-patthana/51-Kusalattika-sappaccayadukaṃ.html"}, {"name": "कुशल-तिक तथा आसव-समूह", "href": "books/07-patthana/52-Kusalattika-āsavadukaṃ.html"}, {"name": "कुशल-तिक तथा महान्तर-द्विक", "href": "books/07-patthana/53-Kusalattika-sārammaṇadukaṃ.html"}, {"name": "कुशल-तिक तथा क्लेश-समूह", "href": "books/07-patthana/54-Kusalattika-kilesadukaṃ.html"}, {"name": "कुशल-तिक तथा त्याज्य धर्म आदि द्विक", "href": "books/07-patthana/55-Kusalattika-dassanenapahātabbadukaṃ.html"}, {"name": "कुशल आदि त्रिक और लौकिक–लोकुत्तर आदि द्विक", "href": "books/07-patthana/56-Kusalattika-sauttaradukaṃ.html"}, {"name": "धर्मों के अनुलोम क्रम में त्रिक–त्रिक पट्ठान", "href": "books/07-patthana/57-Dhammānulome tikatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम क्रम में द्विक–द्विक पट्ठान", "href": "books/07-patthana/58-Dhammānulome dukadukapaṭṭhānaṃ.html"}, {"name": "धर्मों के प्रतिलोम क्रम में त्रिक पट्ठान", "href": "books/07-patthana/59-Dhammapaccanīye tikapaṭṭhānaṃ.html"}, {"name": "धर्मों के प्रतिलोम क्रम में द्विक पट्ठान", "href": "books/07-patthana/60-Dhammapaccanīye dukapaṭṭhānaṃ.html"}, {"name": "धर्मों के प्रतिलोम क्रम में द्विक–त्रिक पट्ठान", "href": "books/07-patthana/61-Dhammapaccanīye dukatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के प्रतिलोम क्रम में त्रिक–द्विक पट्ठान", "href": "books/07-patthana/62-Dhammapaccanīye tikadukapaṭṭhānaṃ.html"}, {"name": "धर्मों के प्रतिलोम क्रम में त्रिक–त्रिक पट्ठान", "href": "books/07-patthana/63-Dhammapaccanīye tikatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के प्रतिलोम क्रम में द्विक–द्विक पट्ठान", "href": "books/07-patthana/64-Dhammapaccanīye dukadukapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम–प्रतिलोम क्रम में त्रिक पट्ठान", "href": "books/07-patthana/65-Dhammānulomapaccanīye tikapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम–निषेध में द्विक-पट्ठान", "href": "books/07-patthana/66-Dhammānulomapaccanīye dukapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम–निषेध में द्विक–तिक-पट्ठान", "href": "books/07-patthana/67-Dhammānulomapaccanīye dukatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम–निषेध में तिक–द्विक-पट्ठान", "href": "books/07-patthana/68-Dhammānulomapaccanīye tikadukapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम–निषेध में तिक–तिक-पट्ठान", "href": "books/07-patthana/69-Dhammānulomapaccanīye tikatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के अनुलोम–निषेध में द्विक–द्विक-पट्ठान", "href": "books/07-patthana/70-Dhammānulomapaccanīye dukadukapaṭṭhānaṃ.html"}, {"name": "धर्मों के निषेध–अनुलोम में तिक-पट्ठान", "href": "books/07-patthana/71-Dhammapaccanīyānulome tikapaṭṭhānaṃ.html"}, {"name": "धर्मों के निषेध–अनुलोम में द्विक-पट्ठान", "href": "books/07-patthana/72-Dhammapaccanīyānulome dukapaṭṭhānaṃ.html"}, {"name": "धर्मों के निषेध–अनुलोम में द्विक–तिक-पट्ठान", "href": "books/07-patthana/73-Dhammapaccanīyānulome dukatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के निषेध–अनुलोम में तिक–द्विक-पट्ठान", "href": "books/07-patthana/74-Dhammapaccanīyānulome tikadukapaṭṭhānaṃ.html"}, {"name": "धर्मों के निषेध–अनुलोम में तिक–तिक-पट्ठान", "href": "books/07-patthana/75-Dhammapaccanīyānulome tikatikapaṭṭhānaṃ.html"}, {"name": "धर्मों के निषेध–अनुलोम में द्विक–द्विक-पट्ठान", "href": "books/07-patthana/76-Dhammapaccanīyānulome dukadukapaṭṭhānaṃ.html"}]}];
  const shelfNav = document.querySelector('.shelf-nav');
  if (shelfNav) {
    const homeLink = shelfNav.querySelector('a[href$="index.html"]');
    const rootPrefix = homeLink ? new URL(homeLink.href).pathname.replace(/index\.html$/, '') : '/';
    const here = decodeURIComponent(location.pathname);
    const makeItem = (node, depth) => {
      const href = rootPrefix + node.href.split('/').map(encodeURIComponent).join('/').replace('%23', '#');
      const path = decodeURIComponent(new URL(href, location.href).pathname);
      const isCurrent = here === path;
      const inBranch = here.startsWith(path.replace(/index\.html$/, ''));
      if (!node.children?.length) {
        const a = document.createElement('a');
        a.href = href; a.textContent = node.name;
        a.dataset.shelfItem = node.name; a.className = 'tree-leaf';
        if (isCurrent) a.setAttribute('aria-current', 'page');
        return a;
      }
      const details = document.createElement('details');
      details.className = 'tree-node';
      if (inBranch) details.open = true;
      const summary = document.createElement('summary');
      const link = document.createElement('a');
      link.href = href; link.textContent = node.name; link.dataset.shelfItem = node.name;
      if (isCurrent) link.setAttribute('aria-current', 'page');
      link.addEventListener('click', event => event.stopPropagation());
      summary.append(link);
      const kids = document.createElement('div');
      kids.className = 'tree-children';
      node.children.forEach(child => kids.append(makeItem(child, depth + 1)));
      details.append(summary, kids);
      return details;
    };
    const group = shelfNav.querySelector('details');
    if (group) {
      const summary = group.querySelector('summary');
      if (summary) summary.textContent = 'अभिधम्मपिटक';
      group.replaceChildren(summary, ...contentsTree.map(book => makeItem(book, 1)));
      group.classList.add('tree-root');
    }
  }
  const shelfLinks = [...document.querySelectorAll('[data-shelf-item]')];
  // Highlight the closest shelf entry for this page. This must run after the
  // tree is injected above so shelfLinks includes the tree links; an exact
  // tree match already carries aria-current="page" and keeps it.
  const shelfPath = location.pathname.replace(/index\.html$/, '').replace(/\/$/, '') || '/';
  const activeShelf = shelfLinks.filter(link => {
    const path = new URL(link.href).pathname.replace(/index\.html$/, '').replace(/\/$/, '') || '/';
    return path === '/' ? shelfPath === '/' : shelfPath === path || shelfPath.startsWith(path + '/');
  }).sort((a, b) => b.pathname.length - a.pathname.length)[0];
  if (activeShelf && !activeShelf.hasAttribute('aria-current')) activeShelf.setAttribute('aria-current', 'location');
  const shelfSearch = document.getElementById('shelf-search');
  shelfSearch?.addEventListener('input', () => {
    const query = shelfSearch.value.trim().toLocaleLowerCase();
    let matches = 0;
    shelfLinks.forEach(link => {
      link.hidden = !link.dataset.shelfItem.toLocaleLowerCase().includes(query);
      if (!link.hidden) matches++;
    });
    if (query) shelfLinks.forEach(link => {
      if (!link.hidden) { let el = link.parentElement; while (el) { if (el.tagName === 'DETAILS') el.open = true; el = el.parentElement; } }
    });
    const empty = document.getElementById('shelf-empty');
    if (empty) empty.hidden = matches !== 0;
  });
  // Tipitaka-style page tree: derive Book → Chapter → Section headings from
  // the rendered translation, so the left outline follows every reader.
  const outline = document.getElementById('page-outline-list');
  const outlineSource = document.querySelector('.parallel-translation .reading') || document.querySelector('.parallel-source .reading');
  if (outline && outlineSource) {
    const headings = [...outlineSource.querySelectorAll('h1,h2,h3,h4,h5,h6')];
    headings.forEach((heading, index) => {
      if (!heading.id) heading.id = `outline-${index + 1}`;
      const li = document.createElement('li');
      li.className = `outline-level-${heading.tagName.slice(1)}`;
      const link = document.createElement('a');
      link.href = `#${heading.id}`;
      link.textContent = heading.textContent.trim();
      link.addEventListener('click', event => { event.preventDefault(); heading.scrollIntoView({block:'start', behavior:smooth()}); history.replaceState(null, '', `#${heading.id}`); });
      li.append(link); outline.append(li);
    });
    if (!headings.length) outline.closest('.page-outline')?.setAttribute('hidden', '');
  } else outline?.closest('.page-outline')?.setAttribute('hidden', '');

  const widthChoice = document.getElementById('width-choice');
  const customWidth = document.getElementById('custom-width');
  const widthButtons = [...document.querySelectorAll('[data-reader-width]')];
  const parallel = document.querySelector('.parallel-reader');
  const independentScroll = document.getElementById('independent-pane-scroll');
  const applyScrollMode = value => {
    const enabled = value === 'independent';
    root.dataset.paneScroll = enabled ? 'independent' : 'page';
    if (independentScroll) independentScroll.checked = enabled;
  };
  // Split readers default to independent pane scrolling; ordinary single-column
  // readers continue to use the page as the scroll container.
  applyScrollMode(read('abhidhamma-pane-scroll') || (parallel ? 'independent' : 'page'));
  independentScroll?.addEventListener('change', () => { const value = independentScroll.checked ? 'independent' : 'page'; save('abhidhamma-pane-scroll', value); applyScrollMode(value); });
  const applyWidth = value => {
    const width = ['small', 'medium', 'full', 'custom'].includes(value) ? value : (parallel ? 'full' : 'small');
    root.dataset.readerWidth = width;
    if (widthChoice) widthChoice.value = width;
    const custom = Math.min(100, Math.max(50, Number(read('abhidhamma-custom-width')) || 90));
    root.style.setProperty('--custom-reader-width', custom + 'vw');
    if (customWidth) customWidth.value = custom;
    const output = document.getElementById('width-value');
    if (output) output.textContent = custom + '%';
    const field = document.getElementById('custom-width-field');
    if (field) field.hidden = width !== 'custom';
    widthButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.readerWidth === width)));
  };
  applyWidth(read('abhidhamma-reader-width'));
  widthChoice?.addEventListener('change', () => { save('abhidhamma-reader-width', widthChoice.value); applyWidth(widthChoice.value); });
  widthButtons.forEach(button => button.addEventListener('click', () => { save('abhidhamma-reader-width', button.dataset.readerWidth); applyWidth(button.dataset.readerWidth); }));
  customWidth?.addEventListener('input', () => { save('abhidhamma-custom-width', customWidth.value); applyWidth('custom'); });
  const fullscreen = document.getElementById('reader-fullscreen');
  if (fullscreen) {
    fullscreen.hidden = !document.fullscreenEnabled;
    fullscreen.addEventListener('click', async () => {
      try { await (document.fullscreenElement ? document.exitFullscreen() : document.getElementById('main').requestFullscreen()); }
      catch { fullscreen.textContent = 'ब्राउज़र में पूर्ण स्क्रीन उपलब्ध नहीं'; }
    });
    document.addEventListener('fullscreenchange', () => { fullscreen.textContent = document.fullscreenElement ? 'पूर्ण स्क्रीन बंद करें' : 'पूर्ण स्क्रीन'; });
  }

  // Both source scripts are rendered locally from the same archived paragraphs.
  document.querySelectorAll('.pali-switch').forEach(switcher => {
    const buttons = [...switcher.querySelectorAll('[data-pali-view]')];
    const pane = switcher.closest('.parallel-source');
    const roman = pane?.querySelector('.pali-roman');
    const devanagari = pane?.querySelector('.pali-devanagari');
    const activate = button => {
      const selected = button.dataset.paliView === 'devanagari';
      buttons.forEach(item => { item.setAttribute('aria-selected', String(item === button)); item.tabIndex = item === button ? 0 : -1; item.classList.toggle('is-selected', item === button); });
      if (roman) roman.hidden = selected;
      if (devanagari) devanagari.hidden = !selected;
      save('abhidhamma-pali-script', button.dataset.paliView);
    };
    const saved = read('abhidhamma-pali-script') || 'devanagari';
    activate(buttons.find(button => button.dataset.paliView === saved) || buttons[1]);
    buttons.forEach((button, index) => {
      button.addEventListener('click', () => activate(button));
      button.addEventListener('keydown', event => {
        let next;
        if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') next = buttons[(index + 1) % buttons.length];
        if (event.key === 'Home') next = buttons[0];
        if (event.key === 'End') next = buttons[buttons.length - 1];
        if (next) { event.preventDefault(); activate(next); next.focus(); }
      });
    });
  });

  // Appearance preferences are shared by the library, Mūla and commentary readers.
  const themeChoice = document.getElementById('theme-choice');
  const fontChoice = document.getElementById('font-choice');
  const accentChoice = document.getElementById('accent-choice');
  const sourcePaneChoice = document.getElementById('source-pane-color');
  const translationPaneChoice = document.getElementById('translation-pane-color');
  const systemDark = matchMedia('(prefers-color-scheme: dark)');
  const darkThemes = new Set([...themeChoice?.options || []].filter(option => option.dataset.mode === 'dark').map(option => option.value));
  const syncAppearance = () => {
    const mode = root.dataset.theme || (systemDark.matches ? 'dark' : 'light');
    root.dataset.colorMode = darkThemes.has(mode) ? 'dark' : 'light';
    if (themeChoice) themeChoice.value = root.dataset.theme || 'system';
    if (fontChoice) fontChoice.value = root.dataset.font || 'serif';
    if (accentChoice) accentChoice.value = root.dataset.accent || 'default';
  };
  syncAppearance();
  syncQuickTheme();
  systemDark.addEventListener?.('change', syncAppearance);
  for (const [select, attribute, key, fallback] of [
    [themeChoice, 'theme', 'abhidhamma-theme', 'system'],
    [fontChoice, 'font', 'abhidhamma-font', 'serif'],
    [accentChoice, 'accent', 'abhidhamma-accent', 'default'],
  ]) select?.addEventListener('change', () => {
    if (select.value === fallback) delete root.dataset[attribute];
    else root.dataset[attribute] = select.value;
    save(key, select.value);
    syncAppearance();
    syncQuickTheme();
  });
  const paneColors = {
    source: { default: '', slate: '#eef3f6', sand: '#f5efe2', sage: '#edf4ef', lavender: '#f1eff8' },
    translation: { default: '', cream: '#fbf5e8', blue: '#eef5fa', peach: '#fbf0eb', mint: '#edf7f2' },
  };
  const applyPaneColor = (which, value) => {
    const varName = which === 'source' ? '--source-surface' : '--translation-surface';
    root.style.setProperty(varName, paneColors[which][value] || '');
    save(`abhidhamma-${which}-pane-color`, value);
  };
  for (const [select, which] of [[sourcePaneChoice, 'source'], [translationPaneChoice, 'translation']]) {
    const value = read(`abhidhamma-${which}-pane-color`) || 'default';
    if (select) select.value = value;
    applyPaneColor(which, value);
    select?.addEventListener('change', () => applyPaneColor(which, select.value));
  }

  // Reading size: shared across books, applied to the reading column only.
  // Without a saved size the stylesheet decides (smaller on phones).
  const reading = document.querySelectorAll('.reading');
  const dec = document.getElementById('font-dec');
  const inc = document.getElementById('font-inc');
  const stored = Number(read('abhidhamma-font-size') || read(book + '-font-size'));
  let size = Number.isFinite(stored) && stored > 0 ? stored : null;
  const current = () => size ?? ((reading.length ? parseFloat(getComputedStyle(reading[0]).fontSize) : parseFloat(getComputedStyle(root).getPropertyValue('--reading-size'))) || 20);
  const setSize = () => {
    if (size !== null) {
      // Mobile readers may need a compact 12px setting; keep the lower bound
      // readable while allowing the user's explicit choice to persist.
      size = Math.max(12, Math.min(30, Math.round(size)));
      root.style.setProperty('--reading-size', size + 'px');
    } else root.style.removeProperty('--reading-size');
    if (dec) dec.disabled = current() <= 12;
    if (inc) inc.disabled = current() >= 30;
    const output = document.getElementById('font-size');
    if (output) output.textContent = devanagari(Math.round(current())) + ' px';
  };
  setSize();
  for (const [button, delta] of [[dec, -2], [inc, 2]]) {
    button?.addEventListener('click', () => { size = current() + delta; setSize(); save('abhidhamma-font-size', size); });
  }
  document.getElementById('appearance-reset')?.addEventListener('click', () => {
    for (const key of ['theme', 'font', 'accent']) delete root.dataset[key];
    save('abhidhamma-theme', 'system');
    save('abhidhamma-font', 'serif');
    save('abhidhamma-accent', 'default');
    save('abhidhamma-source-pane-color', 'default');
    save('abhidhamma-translation-pane-color', 'default');
    save('abhidhamma-pane-scroll', 'page');
    applyScrollMode('page');
    applyPaneColor('source', 'default');
    applyPaneColor('translation', 'default');
    if (sourcePaneChoice) sourcePaneChoice.value = 'default';
    if (translationPaneChoice) translationPaneChoice.value = 'default';
    save('abhidhamma-font-size', '0');
    applyLeading('1.9');
    size = null;
    setSize();
    syncAppearance();
    save('abhidhamma-reader-width', parallel ? 'full' : 'small');
    save('abhidhamma-custom-width', '90');
    applyWidth(parallel ? 'full' : 'small');
  });

  // The preferences panel closes with Escape or a click elsewhere.
  const preferences = document.querySelector('.preferences');
  if (preferences) {
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && preferences.open) { preferences.open = false; preferences.querySelector('summary').focus(); }
    });
    document.addEventListener('click', event => { if (preferences.open && !preferences.contains(event.target)) preferences.open = false; });
  }

  // Jump to an original paragraph number (Devanagari or ASCII digits).
  document.getElementById('jump-form')?.addEventListener('submit', event => {
    event.preventDefault();
    const value = Number(digits(document.getElementById('jump-unit-input').value.trim()));
    const prefix = document.getElementById('jump-kind')?.value || 'unit';
    const target = document.getElementById(prefix + '-' + value);
    const status = document.getElementById('jump-status');
    if (!Number.isInteger(value) || !target) { status.textContent = 'इस क्रमांक का खंड नहीं मिला। ऊपर दी गई सीमा में संख्या लिखें।'; return; }
    status.textContent = '';
    history.replaceState(null, '', '#' + prefix + '-' + value);
    target.scrollIntoView({ block: 'start', behavior: smooth() });
  });

  // Filter the list of books or texts.
  const search = document.getElementById('chapter-search');
  const count = document.getElementById('search-count');
  const rows = [...document.querySelectorAll('.chapter-row')];
  const normalize = value => digits(value.normalize('NFD').replace(/[\u0300-\u036f]/g, '')).toLocaleLowerCase();
  const initialCount = count?.textContent || '';
  const arabic = /[0-9]/.test(initialCount) && !/[०-९]/.test(initialCount);
  const catalogGroups = [...document.querySelectorAll('.catalog-group')];
  let openBeforeSearch = null;
  document.querySelectorAll('[data-catalog-action]').forEach(button => {
    button.addEventListener('click', () => {
      button.closest('.catalog-organized').querySelectorAll('.catalog-group').forEach(group => {
        group.open = button.dataset.catalogAction === 'open';
      });
    });
  });
  search?.addEventListener('input', () => {
    const query = normalize(search.value.trim());
    if (query && !openBeforeSearch) openBeforeSearch = catalogGroups.map(group => group.open);
    let visible = 0;
    rows.forEach(row => { row.hidden = !normalize(row.textContent + ' ' + (row.dataset.section || '')).includes(query); if (!row.hidden) visible++; });
    catalogGroups.forEach((group, index) => {
      const matches = [...group.querySelectorAll('.chapter-row')].some(row => !row.hidden);
      group.hidden = !!query && !matches;
      group.open = query ? matches : (openBeforeSearch?.[index] ?? group.open);
    });
    if (!query) openBeforeSearch = null;
    if (count) count.textContent = query ? `${arabic ? visible : devanagari(visible)} ${count.dataset.noun || 'पाठ'} मिले` : initialCount;
    const empty = document.getElementById('search-empty');
    if (empty) empty.hidden = visible !== 0;
  });

  // Line spacing: shared across books, applied before first paint by THEME_INIT.
  const leadingChoice = document.getElementById('leading-choice');
  const applyLeading = value => {
    const leading = ['1.6', '1.9', '2.2'].includes(value) ? value : '1.9';
    root.style.setProperty('--reading-leading', leading);
    if (leadingChoice) leadingChoice.value = leading;
    save('abhidhamma-line-spacing', leading);
  };
  applyLeading(read('abhidhamma-line-spacing'));
  leadingChoice?.addEventListener('change', () => applyLeading(leadingChoice.value));

  // Reading progress: a quiet hairline under the header.
  const progressBar = document.getElementById('reading-progress-bar');
  if (progressBar) {
    let ticking = false;
    const updateProgress = () => {
      const max = document.documentElement.scrollHeight - innerHeight;
      progressBar.style.transform = `scaleX(${max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0})`;
      ticking = false;
    };
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(updateProgress); } }, { passive: true });
    addEventListener('resize', updateProgress);
    updateProgress();
  }

  // Bookmarks and recent history, kept only in this browser (no account).
  const parseList = key => { try { const value = JSON.parse(read(key) || '[]'); return Array.isArray(value) ? value : []; } catch { return []; } };
  const pageTitle = (document.querySelector('.page-heading h1')?.textContent || document.title).trim();
  const here = location.pathname + location.hash;
  const renderPersonal = (listId, emptyId, items) => {
    const list = document.getElementById(listId);
    const empty = document.getElementById(emptyId);
    if (!list) return;
    list.replaceChildren(...items.map(item => {
      const li = document.createElement('li');
      const link = document.createElement('a');
      link.href = item.url;
      link.textContent = item.title;
      li.append(link);
      return li;
    }));
    if (empty) empty.hidden = items.length > 0;
  };
  let bookmarks = parseList('abhidhamma-bookmarks');
  const bookmarkToggle = document.getElementById('bookmark-toggle');
  const syncBookmark = () => {
    const saved = bookmarks.some(item => item.url === here);
    if (bookmarkToggle) {
      bookmarkToggle.setAttribute('aria-pressed', String(saved));
      bookmarkToggle.textContent = saved ? 'बुकमार्क हटाएँ' : 'बुकमार्क';
    }
    renderPersonal('bookmark-list', 'bookmark-empty', bookmarks);
  };
  const toggleBookmark = () => {
    bookmarks = bookmarks.some(item => item.url === here)
      ? bookmarks.filter(item => item.url !== here)
      : [{ title: pageTitle, url: here }, ...bookmarks].slice(0, 50);
    save('abhidhamma-bookmarks', JSON.stringify(bookmarks));
    syncBookmark();
  };
  bookmarkToggle?.addEventListener('click', toggleBookmark);
  syncBookmark();
  if (kind === 'reading') {
    const historyItems = [{ title: pageTitle, url: location.pathname },
      ...parseList('abhidhamma-history').filter(item => item.url !== location.pathname)].slice(0, 8);
    save('abhidhamma-history', JSON.stringify(historyItems));
    renderPersonal('history-list', 'history-empty', historyItems);
  } else renderPersonal('history-list', 'history-empty', parseList('abhidhamma-history'));

  // Quiet keyboard shortcuts: / searches the shelf, B toggles the bookmark.
  document.addEventListener('keydown', event => {
    const target = event.target;
    if (event.metaKey || event.ctrlKey || event.altKey || target.matches('input, select, textarea, [contenteditable]')) return;
    if (event.key === '/' && shelfSearch) { event.preventDefault(); if (shelf) shelf.open = true; shelfSearch.focus(); }
    if ((event.key === 'b' || event.key === 'B') && bookmarkToggle) toggleBookmark();
  });

  // Resume reading inside this book.
  const lastKey = book + '-last-reading';
  const resume = document.getElementById('resume-reading');
  const last = read(lastKey) || '';
  if (resume && /^[^/#?]+\.html#(?:unit|tika|duka)-\d+$/.test(last) && !last.startsWith('pali-')) {
    resume.href = last;
    resume.hidden = false;
  }
  if (kind === 'reading' && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(entry => entry.isIntersecting);
      if (visible.length) save(lastKey, page + '#' + visible[0].target.id);
    }, { rootMargin: '-5% 0px -65% 0px' });
    document.querySelectorAll('.reading .unit-anchor').forEach(anchor => observer.observe(anchor));
  }
})();
