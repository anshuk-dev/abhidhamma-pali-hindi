# अभिधम्म — पाली से हिंदी ग्रंथालय

सात मूल ग्रंथ पारम्परिक क्रम में। धम्मसंगणी, विभंग, धातुकथा, पुग्गलपञ्ञत्ति, कथावत्थु और पट्ठान के पूरे हिंदी पाठ एक ही `books/` folder में हैं। **यमक का अनुवाद जारी: मूलयमक और खन्धयमक पूरे; आयतनयमक का प्रज्ञप्तिवार १–१७, पूरा उत्पत्ति-विभाग १८–११९ तथा निरोध का वर्तमान १२०–१३१, अतीत १३२, अनागत १३३–१५० और वर्तमान–अतीत १५१–१६५ तथा पूरा वर्तमान–अनागत १६६–१८३ तथा अतीत–अनागत के सकारात्मक व्यक्ति, स्थान और व्यक्ति–स्थान प्रश्न १८४–१९२ उपलब्ध। कुल ५०२/२०८८ अनुच्छेद, १५८६ शेष।** सहज अनुवाद, अलग भावार्थ और केवल आवश्यक टिप्पणी।

[साझा निजी ऑनलाइन ग्रंथालय](https://dhammasangani-hindi-study.savoryrain2.chatgpt.site) — अधिकृत ChatGPT खाते से खोलें।

| क्रम | ग्रंथ | हिंदी Markdown | स्थिति |
| --- | --- | --- | --- |
| 1 | धम्मसंगणी | [धम्मसंगणी](books/01-dhammasangani/3-Abhidhammapiṭaka/01-Dhammasaṅgaṇīpāḷi-Hindi/) | पूरा |
| 2 | विभंग | [हिंदी Markdown](books/02-vibhanga/3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi-Hindi/) | पूरा; १८/१८ अध्याय, सभी १०४० उपलब्ध मूल क्रमांक, बिना क्रमांक वाले आरम्भ और प्रकरण-समापन। पाठगत सीमाएँ सम्बन्धित अंशों में स्पष्ट हैं |
| 3 | धातुकथा | [हिंदी Markdown](books/03-dhatukatha/3-Abhidhammapiṭaka/03-Dhātukathāpāḷi-Hindi/) | पूरा; उद्देस और चौदहों नय, ५१८/५१८ मूल क्रमांक, १५/१५ फ़ाइलें, गाथाएँ और ग्रंथ-समापन। पाठगत सीमाएँ अलग स्पष्ट |
| 4 | पुग्गलपञ्ञत्ति | [हिंदी Markdown](books/04-puggalapannatti/3-Abhidhammapiṭaka/04-Puggalapaññattipāḷi-Hindi/) | पूरा; मातिका १–१६ और निर्देश १–२०९, २२५/२२५ उपलब्ध इकाइयाँ, २/२ फ़ाइलें, सभी विभाग और ग्रंथ-समापन। दोनों भागों के क्रमांक अलग हैं |
| 5 | कथावत्थु | [कथावत्थु](books/05-kathavatthu/3-Abhidhammapiṭaka/05-Kathāvatthupāḷi-Hindi/) | पूरा |
| 6 | यमक | [हिंदी Markdown](books/06-yamaka/3-Abhidhammapiṭaka/06-Yamakapāḷi-Hindi/) | जारी; मूलयमक और खन्धयमक पूरे; आयतनयमक १–१९२; २/१० पाठ पूरे; कुल २०८८ में ५०२ उपलब्ध और १५८६ शेष |
| 7 | पट्ठान | [पट्ठान](books/07-patthana/3-Abhidhammapiṭaka/07-Paṭṭhānapāḷi-Hindi/) | पूरा |

[सक्रिय goal और प्रकाशन-क्रम](ABHIDHAMMA_GOAL.md)। अनुवाद की उपलब्धता स्वतंत्र विशेषज्ञ स्वीकृति का प्रमाण नहीं है।

## रीडर बनाना

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build_library.py
python3 scripts/build_library.py --check
python3 -m http.server 8770 --directory dist
```

Private repository; GitHub Pages बंद। Sites का owner-private प्रकाशन अलग चरण है। पुराने अलग repos/Sites सुरक्षित हैं; आगे साझा संग्रह मुख्य प्रकाशन-स्थान है।
