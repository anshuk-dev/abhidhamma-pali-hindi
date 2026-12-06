# अभिधम्म — पाली से हिंदी ग्रंथालय

सात मूल ग्रंथ पारम्परिक क्रम में। धम्मसंगणी, विभंग, धातुकथा, पुग्गलपञ्ञत्ति, कथावत्थु और पट्ठान के पूरे हिंदी पाठ एक ही `books/` folder में हैं। **सातों ग्रंथों के उपलब्ध मूल-पाठ का हिंदी अनुवाद पूरा है। यमक के १०/१० पाठ और २०८८/२०८८ मूल अनुच्छेद, इन्द्रिययमक और अंतिम समापन सहित, उपलब्ध हैं।** सहज अनुवाद, अलग भावार्थ और केवल आवश्यक टिप्पणी।

[पासकोड से सुरक्षित Cloudflare ग्रंथालय](https://abhidhamma-hindi-library.anshu-airesearch.workers.dev/) — सातों मूल ग्रंथ, पूरी अट्ठसालिनी के २५० और पूरी सम्मोहविनोदनी के २७९ हिंदी पाठ। प्रकाशन और update विधि [cloudflare/README.md](cloudflare/README.md) में है।

[पूर्व ChatGPT ग्रंथालय](https://dhammasangani-hindi-study.books-anshu.chatgpt.site/) — अधिकृत ChatGPT खाते से खुलता है; उसकी संपादन पहुँच की समस्या रिपोर्ट की गई है और वहाँ सम्मोहविनोदनी के १०० पाठ वाला संस्करण अभी है।

| क्रम | ग्रंथ | हिंदी Markdown | स्थिति |
| --- | --- | --- | --- |
| 1 | धम्मसंगणी | [धम्मसंगणी](books/01-dhammasangani/3-Abhidhammapiṭaka/01-Dhammasaṅgaṇīpāḷi-Hindi/) | पूरा |
| 2 | विभंग | [हिंदी Markdown](books/02-vibhanga/3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi-Hindi/) | पूरा; १८/१८ अध्याय, सभी १०४० उपलब्ध मूल क्रमांक, बिना क्रमांक वाले आरम्भ और प्रकरण-समापन। पाठगत सीमाएँ सम्बन्धित अंशों में स्पष्ट हैं |
| 3 | धातुकथा | [हिंदी Markdown](books/03-dhatukatha/3-Abhidhammapiṭaka/03-Dhātukathāpāḷi-Hindi/) | पूरा; उद्देस और चौदहों नय, ५१८/५१८ मूल क्रमांक, १५/१५ फ़ाइलें, गाथाएँ और ग्रंथ-समापन। पाठगत सीमाएँ अलग स्पष्ट |
| 4 | पुग्गलपञ्ञत्ति | [हिंदी Markdown](books/04-puggalapannatti/3-Abhidhammapiṭaka/04-Puggalapaññattipāḷi-Hindi/) | पूरा; मातिका १–१६ और निर्देश १–२०९, २२५/२२५ उपलब्ध इकाइयाँ, २/२ फ़ाइलें, सभी विभाग और ग्रंथ-समापन। दोनों भागों के क्रमांक अलग हैं |
| 5 | कथावत्थु | [कथावत्थु](books/05-kathavatthu/3-Abhidhammapiṭaka/05-Kathāvatthupāḷi-Hindi/) | पूरा |
| 6 | यमक | [हिंदी Markdown](books/06-yamaka/3-Abhidhammapiṭaka/06-Yamakapāḷi-Hindi/) | पूरा; १०/१० पाठ, सभी २०८८/२०८८ उपलब्ध मूल क्रमांक और ग्रंथ-समापन |
| 7 | पट्ठान | [पट्ठान](books/07-patthana/3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi/) | पूरा |

[सक्रिय goal और प्रकाशन-क्रम](ABHIDHAMMA_GOAL.md)। अनुवाद की उपलब्धता स्वतंत्र विशेषज्ञ स्वीकृति का प्रमाण नहीं है।

## रीडर बनाना

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build_library.py
python3 scripts/build_library.py --check
python3 -m http.server 8770 --directory dist
```

मुखपृष्ठ और सातों रीडर एक ही रूप-रेखा से बनते हैं: `theme/style.css`, `theme/reader.js` और पृष्ठ-ढाँचा `scripts/site_theme.py` ([रूप-रेखा के नियम](theme/DESIGN.md))। धम्मसंगणी, कथावत्थु और पट्ठान के रीडर अपने ग्रंथ-folder में बनते हैं। `theme/` या इनके builder बदलें तो ऊपर के build से पहले इन्हें फिर बनाएँ:

```sh
python3 books/01-dhammasangani/scripts/build_dhammasangani_reader.py
python3 books/05-kathavatthu/scripts/build_kathavatthu_reader.py
python3 books/07-patthana/scripts/build_minimal_reader.py
```

CI इन तीनों का `--check`, पट्ठान का validator और फिर पूरे ग्रंथालय का `--check` चलाता है।

Private repository; GitHub Pages बंद। Sites का owner-private प्रकाशन अलग चरण है। पुराने अलग repos/Sites सुरक्षित हैं; आगे साझा संग्रह मुख्य प्रकाशन-स्थान है।

## अट्ठकथा — अलग संरचित विभाग

[अट्ठकथा-संग्रह](atthakatha/README.md) में अट्ठसालिनी, सम्मोहविनोदनी और पञ्चप्रकरण-अट्ठकथा अलग क्रम में हैं। अट्ठसालिनी का पूरा उपलब्ध पाठ p0–p2488 में २५० हिंदी पाठों और सम्मोहविनोदनी का पूरा उपलब्ध पाठ p0–p2345 में २७९ हिंदी पाठों में अनूदित है। दोनों में ग्रन्थारम्भ, सभी विभाग और अंतिम उपसंहार शामिल हैं। सहज अर्थनिष्ठ अनुवाद, अलग भावार्थ, आवश्यक टीका-संदर्भ और वास्तविक पाठ-संशय सम्बन्धित पाठों में सुरक्षित हैं। कुल ५२९ अट्ठकथा हिंदी पाठ तैयार हैं। अब पञ्चप्रकरण-अट्ठकथा के क्रम धातुकथा → पुग्गलपञ्ञत्ति → कथावत्थु → यमक → पट्ठान में पूरा अनुवाद शेष है। उसका सुरक्षित स्रोत `atta-ap-pp` २६११ स्थानों का है। स्रोत-गणना में शीर्षक और गाथा-पंक्तियाँ भी हैं; यह गद्य-अनुच्छेदों की संख्या नहीं है। पूरे तीन-संग्रह goal का कार्य जारी है।

[सक्रिय अट्ठकथा goal](ATTHAKATHA_GOAL.md) · [अनुवाद-पद्धति](ATTHAKATHA_PLAN.md)
