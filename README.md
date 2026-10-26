# अभिधम्म — पाली से हिंदी ग्रंथालय

सात मूल ग्रंथ पारम्परिक क्रम में। धम्मसंगणी, कथावत्थु और पट्ठान के पूरे हिंदी पाठ एक ही `books/` folder में हैं। शेष क्रम: **विभंग → धातुकथा → पुग्गलपञ्ञत्ति → यमक**। सहज अनुवाद, अलग भावार्थ और केवल आवश्यक टिप्पणी।

[साझा निजी ऑनलाइन ग्रंथालय](https://dhammasangani-hindi-study.savoryrain2.chatgpt.site) — अधिकृत ChatGPT खाते से खोलें।

| क्रम | ग्रंथ | हिंदी Markdown | स्थिति |
| --- | --- | --- | --- |
| 1 | धम्मसंगणी | [धम्मसंगणी](books/01-dhammasangani/3-Abhidhammapiṭaka/01-Dhammasaṅgaṇīpāḷi-Hindi/) | पूरा |
| 2 | विभंग | [हिंदी Markdown](books/02-vibhanga/3-Abhidhammapiṭaka/02-Vibhaṅgapāḷi-Hindi/) | खन्धविभंग, आयतनविभंग, धातुविभंग, सच्चविभंग और इन्द्रियविभंग पूरे; ५/१८ अध्याय; पटिच्चसमुप्पादविभंग २२५–२७१ के उपलब्ध क्रमांक; सुत्तन्त, अभिधम्म की मातिका तथा पहले अकुशल के प्रत्यय, हेतु और सम्प्रयुक्त-चतुष्क पूरे; अगला अन्योन्य-चतुष्क २७२ |
| 3 | धातुकथा | अभी शेष | क्रम में शेष |
| 4 | पुग्गलपञ्ञत्ति | अभी शेष | क्रम में शेष |
| 5 | कथावत्थु | [कथावत्थु](books/05-kathavatthu/3-Abhidhammapiṭaka/05-Kathāvatthupāḷi-Hindi/) | पूरा |
| 6 | यमक | अभी शेष | क्रम में शेष |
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
