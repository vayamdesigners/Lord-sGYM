"""Every approved question and answer, in one place.

The FAQ page, the home and visit pages, and the chat assistant all read this file, so an answer
is only ever changed here. Then run build.py.

Each entry: id, question, answer, and extra words people type when they mean this question
(English, and romanised Hindi, Urdu, Telugu, Tamil, Kannada and Marathi) for the chat to match on.
Facts come from the gym's own site. Nothing here states a price, a result or a date."""

GROUPS = [
 ('visit', 'Timings, fees and finding us', [
  ('timings', 'What are the gym timings?', 'Mornings 6:30 to 11:30, evenings 4:30 to 10:00. If you are coming a long way, call first on 63058 14045.',
   'timing timings time hours open close opening closing morning evening sunday holiday when samay kab khula bandh samayam eppudu neram epodhu hottu yavaga vel kadhi waqt baje khulta avutundi thirakkum ughadte'),
  ('where', 'Where is Lord\'s Gym?', 'Third floor, above Silver Plate Multi Cuisine Restaurant, opposite Nakshatra Hospitals, Road No. 1, Sai Nagar, Alkapuri, Nagole. From Nagole Metro Station, follow the map to Nakshatra Hospitals, then look up.',
   'where address location located map directions route reach near landmark metro parking kahan pata ekkada chirunama enge enga engu mugavari elli vilasa kuthe patta'),
  ('fees', 'What are the gym fees?', 'It depends on the length of the plan and how much coaching you want. Message us on WhatsApp and we will send the current fees, including any admission fee, before you decide anything.',
   'fee fees price prices cost charge charges rate rates amount package packages money rupees kitna kitne paisa paise kharcha entha dabbu dharalu evvalavu kattanam eshtu shulka kiti paise qeemat'),
  ('plans', 'Which membership plans can I choose from?', 'Ask about monthly, three-month, six-month and annual plans. If you are not sure the habit will hold, start with a month. You can add personal training to any of them.',
   'plan plans membership member monthly month quarterly yearly annual join joining duration sadasyata sabhyatvam uruppinar sadasyatva'),
  ('look', 'Can I see the gym before I join?', 'Yes. Message us first so that a coach is free to show you round. Look at the floor at the hour you would really train.',
   'see visit look tour show trial demo free before try first dekhna chudali paarkka nodalu baghu'),
  ('offers', 'Are there joining offers?', 'Sometimes. Ask on WhatsApp what is running this month.',
   'offer offers discount deal festival new year student couple chhoot thaggimpu salugai riyayiti savlat'),
  ('bring', 'What should I bring on the first day?', "Shoes with a good grip and a small bottle of water. If you have a health problem, bring the report for it.",
   'bring wear carry clothes dress shoes bottle towel first day kya lana kapde emi thevali enna tharali'),
  ('contact', 'How do I contact the gym?', 'Call 63058 14045 or 63012 04045, or send a WhatsApp message to 63058 14045. We are @lords_gym on Instagram.',
   'contact call phone number mobile whatsapp instagram talk speak person owner manager sampark baat phone nambar'),
 ]),
 ('start', 'Before you start', [
  ('beginner', 'I have never been to a gym. Can I start?', 'Yes. Beginners start with basic movements and light weights, and learn each machine step by step. Nobody expects you to know anything on the first day.',
   'beginner new never first start starting experience zero scared shy nervous naya shuruaat kotha modalu puthusu hosa navin'),
  ('whygym', 'Why should I join a gym at all?', 'Because muscle fades when you do not use it, and home weights stop growing when you do. The World Health Organization asks adults to work their muscles on at least two days a week. A gym gives you the weights, the room and someone who notices when you stop coming.',
   'why join gym reason reasons benefit benefits need useful home workout kyun fayda enduku upayogam yen payan yaake prayojana ka fayde faida'),
  ('whylords', 'Why Lord\'s Gym and not another one?', 'Because one coach plans your training and your food together. Coach Krishna is a certified personal trainer with a diploma in dietetics. We also coach people with diabetes, thyroid, blood pressure or PCOS, alongside their doctor, and we will not promise you a number. Visit two or three gyms and compare. We are happy to be compared.',
   'why lords lord special different better best other others another compare choose unique benefits kyun khaas enduku pratyekam yen sirappu yaake vishesha'),
  ('age', 'Am I too old, or too young?', 'Adults can start strength training at any age, and it matters more after 40, not less. If you are under 18, come with a parent and talk to the coach first.',
   'age old young senior 40 45 50 55 60 65 70 years limit teenager teen child kids son daughter boy parents elderly umar vayasu vayathu vayassu vay umr'),
  ('days', 'How many days a week do I need?', 'Two or three strength sessions are enough to begin with, plus walking on the other days. Coming twice every week beats coming six times in one week and then never.',
   'days week often frequency daily schedule rest sessions kitne din enni rojulu ethana naal eshtu dina kiti divas'),
  ('results', 'How soon will I see results?', 'Most people feel stronger within a few weeks. Changes you can see take months, and they depend on your health, sleep, food and attendance. Nobody can honestly promise you a number by a date.',
   'result results soon long fast quick month weeks change transformation see kab tak asar enni rojullo phalitam evvalavu naal'),
  ('bodybuilder', 'Is it only for bodybuilders?', 'No. People come to get stronger, lose weight, look after a health condition or simply move more.',
   'bodybuilder bodybuilding heavy only men normal people bulky'),
  ('women', 'Can women join?', 'Yes. Message us and we will go through timings and training preferences with you. It is not a women-only gym. Lifting will not make you bulky by accident.',
   'women woman ladies lady girl girls female wife mother separate timing batch mahila aurat aadavallu sthree penngal mahile bayka khawateen'),
 ]),
 ('train', 'Training', [
  ('pt', 'Do you offer personal training?', 'Yes, in three ways. One-to-one gives you full attention every session. Full-month puts a trainer beside your routine all month. Alternate-day is coached every other day, and you practise in between.',
   'personal training trainer one coaching private pt alternate full month vyaktigat vyaktigatha'),
  ('coach', 'Who is Coach Krishna?', 'M. Vamshi Krishna founded Lord\'s Gym. He is a certified personal trainer with a diploma in dietetics, and he worked as a fitness consultant with HealthifyMe before this.',
   'coach krishna vamshi trainer owner founder certificate certified qualified qualification experience who kaun evaru yaar yaaru kon'),
  ('floor', 'What equipment do you have?', 'Free weights, machines, treadmills and cycles, wooden lifting boards and a turf lane, all on one open floor.',
   'equipment machine machines treadmill cycle dumbbell barbell rack bench facilities facility turf saman yantralu'),
  ('muscle', 'How do I build muscle?', 'Work each muscle about twice a week, stop a rep or two before you fail, and write down what you lifted. Next time, do one more rep or a little more weight. Then eat enough protein and sleep.',
   'muscle muscles build building bulk gain mass size bigger biceps chest arms skinny weight gain body banana kandaralu thasai snayu'),
  ('belly', 'Can I lose only belly fat?', 'Nobody can choose where fat leaves from. Exercises for one area strengthen the muscle there. Fat comes off from all over, with training, food and time.',
   'belly fat tummy stomach waist side abs six pack reduce lose pet charbi potta kovvu thoppai hotte pot taggali thaggali'),
  ('weight', 'How do I lose weight?', 'Train the big muscles, walk more, keep home food but look honestly at portions, oil and evening snacks, and review every month. We do not do crash diets, and we do not promise kilos by a date.',
   'weight loss lose losing slim fat obesity overweight kilos kg reduce vajan wajan baruvu edai thooka kam motapa taggali thaggali taggadam kuraikka ilisodu ghatana'),
  ('cardio', 'Cardio or weights: which is better?', 'Both have a job. Weights keep your muscle while you lose fat. Cardio builds your heart and stamina. If you only have time for two sessions, lift, and walk on the other days.',
   'cardio weights running treadmill walk walking which better hiit cycling'),
  ('supplements', 'Do I need protein powder or supplements?', 'No. Start with food: dal, eggs, curd, paneer, soya, chicken. India\'s National Institute of Nutrition advises against protein powders for building muscle. Stay away from steroids and SARMs, and ask your doctor before you take any supplement.',
   'protein powder whey supplement supplements creatine preworkout steroid steroids sarms fat burner tablets'),
 ]),
 ('food', 'Food', [
  ('diet', 'Will you give me a diet plan?', 'We give practical food guidance built around what your home already cooks. It is food education, not a medical diet. If you have a diagnosed condition, your doctor or clinical dietitian comes first.',
   'diet plan food nutrition nutritionist dietitian dietician meal eat eating khana aahar aaharam unavu oota jevan ghiza'),
  ('rice', 'Do I have to give up rice?', 'No. Keep one heap instead of two, and give the other heap\'s place to dal or vegetables.',
   'rice chawal annam biyyam saadam arisi anna bhaat roti chapati carbs carb wheat jowar millet'),
  ('veg', 'I am vegetarian. Can I get enough protein?', 'Yes. Dal, chana, rajma, sprouts, curd, paneer, milk and soya all count. Put one of them in every meal instead of all of them at dinner.',
   'vegetarian veg vegan protein paneer dal soya sprouts eggless shakahari shakaharam saivam sasyahari'),
 ]),
 ('health', 'Health conditions', [
  ('condition', 'I have diabetes, thyroid, BP or PCOS. Can I join?', 'Many people with these conditions can exercise with the right plan. Ask your doctor first, then tell us what they said. We plan inside those limits.',
   'diabetes diabetic sugar thyroid bp blood pressure hypertension pcos pcod cholesterol fatty liver condition disease heart patient madhumeh cheeni chakkera sarkarai sakkare madhumeha shugar'),
  ('cure', 'Can exercise cure diabetes or thyroid?', 'We never say that. Training and food can support your treatment and make you stronger. They do not replace your doctor or your medicines.',
   'cure cured permanent reverse reversal treat treatment heal ilaj nayam gunam upachara upchar'),
  ('medicine', 'Can I stop my medicines once I start training?', 'Not on our advice. Only your doctor can change a medicine. Tell them you have started training, because some doses may need a review.',
   'medicine medicines tablet tablets insulin stop dose dawai dawa mandulu marunthu aushadhi aushadh'),
  ('pain', 'I have knee, back or shoulder pain. Can I train?', 'Often yes, with changes. If the pain is new, severe or getting worse, see a doctor first. Tell the coach before you begin, so we can pick movements that do not hurt.',
   'pain knee back shoulder neck injury injured joint slip disc surgery hurt dard noppi vali novu dukh'),
  ('pregnancy', 'Can I train during or after pregnancy?', 'Only after your own doctor says yes. Bring what they told you, and we will plan around it.',
   'pregnancy pregnant delivery baby postpartum after caesarean garbh garbhini karppam garbhavati hamal'),
  ('emergency', 'What if I feel unwell while training?', 'Stop at once and tell the coach. Chest pain, fainting, sudden weakness or trouble breathing is an emergency. Call 112, or 108 for an ambulance.',
   'unwell dizzy dizziness faint fainting chest pain breath breathing emergency ambulance vomiting heart attack chakkar'),
 ]),
]

# The same extra words in each language's own letters (Hindi, Marathi, Telugu, Tamil, Kannada, Urdu).
NATIVE = {
 'timings': 'समय टाइम टाइमिंग बजे खुलता खुलती खुला बंद कब सुबह शाम रविवार वेळ वाजता उघडते उघडतं कधी సమయం టైమింగ్స్ టైమ్ ఎప్పుడు గంటలకు తెరుస్తారు ఉదయం సాయంత్రం ఆదివారం நேரம் எப்போது மணிக்கு திறக்கும் காலை மாலை ஞாயிறு ಸಮಯ ಯಾವಾಗ ಗಂಟೆಗೆ ತೆರೆಯುತ್ತದೆ ಬೆಳಿಗ್ಗೆ ಸಂಜೆ ಭಾನುವಾರ وقت اوقات ٹائم ٹائمنگ بجے کب کھلتا کھلا بند صبح شام اتوار',
 'where': 'पता कहां कहाँ जगह लोकेशन रास्ता मेट्रो पत्ता कुठे ठिकाण అడ్రస్ చిరునామా ఎక్కడ లొకేషన్ దారి మెట్రో முகவரி எங்கே எங்கு எங்க இடம் வழி மெட்ரோ ವಿಳಾಸ ಎಲ್ಲಿ ಎಲ್ಲಿದೆ ಸ್ಥಳ ದಾರಿ ಮೆಟ್ರೋ پتا پتہ کہاں جگہ لوکیشن راستہ میٹرو',
 'fees': 'फीस फ़ीस शुल्क पैसे रुपये खर्च दाम फी ఫీజు ఫీజులు ధర డబ్బు రూపాయలు ఖర్చు கட்டணம் விலை பணம் ரூபாய் ஃபீஸ் பீஸ் ಶುಲ್ಕ ಫೀಸ್ ಬೆಲೆ ಹಣ ರೂಪಾಯಿ فیس پیسے روپے قیمت خرچ',
 'contact': 'फोन फ़ोन नंबर संपर्क कॉल ఫోన్ నంబర్ సంప్రదించ కాల్ போன் எண் தொடர்பு ஃபோன் ಫೋನ್ ನಂಬರ್ ಸಂಪರ್ಕ فون نمبر رابطہ کال',
 'offers': 'ऑफर छूट डिस्काउंट सवलत ఆఫర్ డిస్కౌంట్ తగ్గింపు சலுகை ஆஃபர் தள்ளுபடி ಆಫರ್ ರಿಯಾಯಿತಿ آفر چھوٹ ڈسکاؤنٹ رعایت',
 'women': 'महिला महिलाएं महिलाओं लड़की लड़कियां औरत लेडीज स्त्री मुली మహిళలు ఆడవాళ్ళు అమ్మాయిలు లేడీస్ స్త్రీలు பெண்கள் பெண் லேடீஸ் ಮಹಿಳೆಯರು ಹುಡುಗಿಯರು ಹೆಣ್ಣು خواتین عورت عورتیں لڑکی لڑکیاں لیڈیز',
 'coach': 'कोच ट्रेनर मालिक प्रशिक्षक కోచ్ ట్రైనర్ ఓనర్ கோச் ட்ரெய்னர் பயிற்சியாளர் ಕೋಚ್ ಟ್ರೈನರ್ ತರಬೇತುದಾರ کوچ ٹرینر مالک',
 'rice': 'चावल रोटी भात चपाती पोळी అన్నం బియ్యం రొట్టె చపాతీ சாதம் சோறு அரிசி சப்பாத்தி ಅನ್ನ ಅಕ್ಕಿ ಚಪಾತಿ چاول روٹی چپاتی',
 'weight': 'वजन मोटापा घटाएं घटाना कम पतला लठ्ठपणा బరువు తగ్గడం తగ్గాలి ఊబకాయం లావు எடை குறைக்க குறைப்பது பருமன் ತೂಕ ಇಳಿಸು ಕಡಿಮೆ ಬೊಜ್ಜು وزن موٹاپا گھٹائیں گھٹانا کم',
 'belly': 'पेट तोंद चर्बी चरबी पोट పొట్ట కొవ్వు தொப்பை வயிறு கொழுப்பு ಹೊಟ್ಟೆ ಕೊಬ್ಬು پیٹ توند چربی',
 'muscle': 'मसल मसल्स बॉडी स्नायू మజిల్ కండరాలు బాడీ தசை பாடி உடல் ಸ್ನಾಯು ಬಾಡಿ مسل مسلز باڈی',
 'supplements': 'प्रोटीन पाउडर पावडर सप्लीमेंट स्टेरॉयड ప్రోటీన్ పౌడర్ సప్లిమెంట్ స్టెరాయిడ్ புரோட்டீன் புரதம் பவுடர் ஸ்டீராய்டு ಪ್ರೋಟೀನ್ ಪೌಡರ್ ಸಪ್ಲಿಮೆಂಟ್ ಸ್ಟೆರಾಯ್ಡ್ پروٹین پاؤڈر سپلیمنٹ اسٹیرائیڈ',
 'diet': 'डाइट डाएट खाना आहार जेवण డైట్ ఆహారం తిండి  டயட் உணவு சாப்பாடு ಡಯಟ್ ಆಹಾರ ಊಟ ڈائٹ کھانا غذا',
 'condition': 'शुगर डायबिटीज मधुमेह थायराइड बीपी पीसीओएस साखर షుగర్ మధుమేహం థైరాయిడ్ బీపీ పీసీఓఎస్ சர்க்கரை சுகர் நீரிழிவு தைராய்டு பிபி ಶುಗರ್ ಮಧುಮೇಹ ಥೈರಾಯ್ಡ್ ಬಿಪಿ شوگر ذیابیطس تھائرائیڈ بی پی',
 'medicine': 'दवा दवाई गोली औषध इंसुलिन మందులు మాత్రలు ఇన్సులిన్ மருந்து மாத்திரை இன்சுலின் ಔಷಧಿ ಮಾತ್ರೆ ಇನ್ಸುಲಿನ್ دوا دوائی گولی انسولین',
 'pain': 'दर्द घुटना घुटने कमर पीठ कंधा दुखतं गुडघा నొప్పి మోకాలు నడుము భుజం வலி முழங்கால் முதுகு தோள் ನೋವು ಮೊಣಕಾಲು ಬೆನ್ನು ಭುಜ درد گھٹنے گھٹنا کمر کندھا',
 'pregnancy': 'गर्भावस्था प्रेगनेंसी गर्भवती गरोदर గర్భం గర్భిణీ ప్రెగ్నెన్సీ கர்ப்பம் கர்ப்பிணி ಗರ್ಭ ಗರ್ಭಿಣಿ حمل حاملہ',
 'emergency': 'चक्कर सीने छाती सांस बेहोश छातीत కళ్ళు తిరగడం ఛాతీ శ్వాస மயக்கம் நெஞ்சு மூச்சு ತಲೆಸುತ್ತು ಎದೆ ಉಸಿರಾಟ چکر سینے سانس بے ہوش',
 'pt': 'पर्सनल ट्रेनिंग పర్సనల్ ట్రైనింగ్ பர்சனல் ட்ரெய்னிங் ಪರ್ಸನಲ್ ಟ್ರೇನಿಂಗ್ پرسنل ٹریننگ',
}
GROUPS = [(g, t, [(i, q, a, k + (' ' + NATIVE[i] if i in NATIVE else '')) for i, q, a, k in qs]) for g, t, qs in GROUPS]

ALL = [(g, *x) for g, _, qs in GROUPS for x in qs]
BY = {x[1]: x for x in ALL}
def pick(*ids): return [(BY[i][2], BY[i][3]) for i in ids]

HOME = ('whygym', 'whylords', 'timings', 'fees', 'condition', 'beginner')
VISIT = ('timings', 'where', 'fees', 'look', 'bring', 'women')
CHAT = ('timings', 'fees', 'where', 'whylords', 'condition')     # the first suggestions in the chat

# What the assistant may also say. Same rule: only what the gym has already told the public.
FACTS = [
 "Name: Lord's Gym, Nagole, Hyderabad. Slogan: One Life. Live Fit. It also calls itself Nagole's Transformation Centre. Motto: from destruction to direction.",
 "Address: 3rd floor, above Silver Plate Multi Cuisine Restaurant, opposite Nakshatra Hospitals, Road No. 1, Sai Nagar, Alkapuri, Nagole, LB Nagar, Hyderabad 500068.",
 "Phone and WhatsApp: 63058 14045. Second phone: 63012 04045. Instagram: @lords_gym. Website: lordsgym.in.",
 "Hours: mornings 6:30 to 11:30 am, evenings 4:30 to 10:00 pm. The website does not say which days or holidays it is closed, so for those say to call.",
 "Founder and coach: M. Vamshi Krishna, called Coach Krishna. Certified Personal Trainer, Diploma in Dietetics, earlier a fitness consultant with HealthifyMe.",
 "Services: gym membership, personal training (one-to-one, full-month, alternate-day), weight management, strength training and muscle building, body recomposition, nutrition guidance, women's fitness, beginner fitness, fitness assessments and progress reviews.",
 "How the coaching works, in five steps on repeat: assess, plan, train, track, improve.",
 "Lifestyle support alongside a doctor's care: diabetes and prediabetes, thyroid conditions, high blood pressure, overweight and obesity, PCOS, PMS and menopause, fatty liver, insulin resistance, cholesterol, low muscle mass, sleep and stress, desk jobs, returning after a long break.",
 "Muscles the coach starts with: diabetes: thighs, glutes, back. Thyroid (underactive): shoulders, hips, thighs. Weight: every big muscle. Blood pressure: thighs, grip, calves, with still holds such as the wall sit, and no breath-holding. PCOS: hips, thighs, waist. Fatty liver: calves, hamstrings, glutes. Menopause: hips, glutes, back. Weak muscles: thighs, glutes, grip.",
 "Food approach: Indian home food, no banned foods, no crash diets. Vegetarian protein: dal, sambar, chana, rajma, green gram, milk, curd, paneer, tofu, soya chunks. Others: eggs, fish, chicken. Vegetables and fruit should cover about half the plate.",
 "The gym is not a medical clinic. It does not diagnose, treat or cure any condition, does not change medicines, and does not promise a weight or a date.",
 "People come from Nagole, Alkapuri, Sai Nagar, LB Nagar, Mansoorabad, Rocktown Colony and Kothapet.",
]
