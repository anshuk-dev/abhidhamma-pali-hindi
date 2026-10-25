# धम्मसंगणी — हिंदी अध्ययन

मूल पाली से सहज, प्रसंगानुकूल और अर्थनिष्ठ हिंदी अनुवाद। अनुवाद से अलग भावार्थ, आवश्यक शब्दार्थ और वास्तव में पढ़े गए अट्ठकथा/टीका-सन्दर्भ। स्वतंत्र विशेषज्ञ समीक्षा शेष है।

**पूरा स्थानीय मूल-पाठ उपलब्ध है:** मातिका के सभी २२ त्रिक और १४२ द्विक तथा चारों कण्डों के मूल अनुच्छेद **१–१६१६**, सभी अंतिम समापन सहित। पाँचों हिंदी Markdown फ़ाइलें अलग भावार्थ और आवश्यक टिप्पणी के साथ हैं। स्वतंत्र विशेषज्ञ समीक्षा शेष है; वास्तविक पाठगत अनिश्चितताएँ सम्बन्धित स्थानों पर स्पष्ट हैं।

- [निजी ऑनलाइन रीडर](https://dhammasangani-hindi-study.savoryrain2.chatgpt.site) — स्वामी के ChatGPT लॉगिन से खोलें।
- [हिंदी Markdown](3-Abhidhammapiṭaka/01-Dhammasaṅgaṇīpāḷi-Hindi/README.md)
- [पूरा goal और प्रकाशन-क्रम](DHAMMASANGANI_GOAL.md)
- [१५ अंशों की नमूना समीक्षा और लागू सुधार](reviews/DHAMMASANGANI_SAMPLE_REVIEW_2026-10-25.md)
- [स्थानीय HTML reader](dist/index.html)

## स्थानीय रीडर

```sh
python3 -m venv .venv
.venv/bin/pip install -r reader-dhammasangani/requirements.txt
.venv/bin/python scripts/build_dhammasangani_reader.py
.venv/bin/python scripts/build_dhammasangani_reader.py --check
python3 -m http.server 8770 --directory dist
```

PRIVATE repository; GitHub Pages बन्द। CI केवल पाठ-क्रम, स्रोत-हैश और reader का मेल जाँचता है; Sites publication अलग चरण है। ऑनलाइन reader स्वामी के ChatGPT लॉगिन के लिए निजी रखा जाता है।

स्रोत: स्थानीय छट्ठ-संगायन त्रिपिटक संकलन, tipitaka.app से प्राप्त पाठ। मूल-स्रोत अपरिवर्तित हैं; हिंदी मूलाधारित अध्ययन-प्रारूप है।
