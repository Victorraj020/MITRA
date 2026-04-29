"""
MITRA Knowledge Seeder
Clears bad AI-generated responses and replaces with
hand-crafted, verified, high-quality responses for all intents.
Run: python seed_knowledge.py
"""

import json
import os
from datetime import datetime

KNOWLEDGE_FILE = os.path.join(os.path.dirname(__file__), "mitra_knowledge.json")

# ─────────────────────────────────────────────────────────────────────────────
# HAND-CRAFTED RESPONSES — Verified, safe, and accurate
# Format: (intent, complexity, domain, user_type, sample_query, response)
# ─────────────────────────────────────────────────────────────────────────────
SEED_DATA = [

    # ══════════ CARDIAC ══════════
    ("symptom_check_cardiac", "very_simple", "medical", "elder",
     "my chest hurts bad",
     "Chest pain is serious. Please sit down right now and rest. Do not move much. If pain stays more than 5 minutes or spreads to your arm or jaw, call 108 immediately. Do not ignore this."),

    ("symptom_check_cardiac", "simple_actionable", "medical", "general",
     "i have chest tightness",
     "Chest tightness can be cardiac. Stop any activity immediately and rest. If accompanied by sweating, arm/jaw pain, or shortness of breath, call 108 now. Chew an aspirin (325mg) if available and not allergic."),

    ("symptom_check_cardiac", "standard", "medical", "general",
     "chest pain and breathing problem",
     "Chest pain with breathing difficulty may indicate a cardiac event or pulmonary embolism. Stop all activity. Call 108 immediately. Do not drive yourself. If aspirin is available and you are not allergic, chew one tablet (325mg). Stay calm and sit upright."),

    # ══════════ FEVER ══════════
    ("symptom_check_fever", "very_simple", "medical", "elder",
     "bukhar hai 2 din se",
     "Aapko 2 din se bukhar hai. Bahut paani piyen. Rest karen. Agar bukhar 103 se zyada ho ya 2 din baad bhi na jaaye, toh doctor ke paas jayen. Ghabrane ki zaroorat nahi hai."),

    ("symptom_check_fever", "simple_actionable", "medical", "general",
     "I have fever since yesterday",
     "For fever: drink plenty of water and fluids. Take paracetamol (500mg) if temperature is above 101F. Rest well and avoid cold water baths. If fever exceeds 103F, persists beyond 2 days, or comes with rash or difficulty breathing, see a doctor immediately."),

    ("symptom_check_fever", "standard", "medical", "general",
     "high fever not going down",
     "Persistent high fever indicates active infection. Stay hydrated, take paracetamol as directed. Monitor temperature every 4 hours. If fever exceeds 104F (40C), is accompanied by severe headache, stiff neck, rash, or confusion, seek emergency care immediately. Do not use aspirin for fever in adults without doctor advice."),

    # ══════════ HEADACHE ══════════
    ("symptom_check_headache", "very_simple", "medical", "elder",
     "sir dard ho raha hai",
     "Sir dard ke liye thoda pani piyen aur andheri jagah mein lete jayen. Screen se door rahen. Agar dard bahut tez ho ya achanak aaye, toh doctor ko dikhaayen."),

    ("symptom_check_headache", "simple_actionable", "medical", "general",
     "I have bad headache",
     "For headache: drink 2 glasses of water immediately as dehydration is the most common cause. Rest in a quiet, dark room. Take paracetamol if needed. Avoid screens. If headache is sudden and extremely severe like a thunderclap, seek emergency help immediately."),

    ("symptom_check_headache", "standard", "medical", "general",
     "severe recurring headaches",
     "Recurring headaches can be tension-type, migraine, or cluster headaches. Track triggers (stress, food, sleep). Stay hydrated and maintain a regular sleep schedule. For migraine, triptans prescribed by a doctor can help. Sudden severe headache with stiff neck or vision changes warrants immediate emergency care."),

    # ══════════ DIZZINESS ══════════
    ("symptom_check_dizziness", "very_simple", "medical", "elder",
     "mujhe chakkar aa rahe hain",
     "Chakkar aa rahe hain toh abhi baith jayen, khade mat rahen. Dheere dheere paani piyen. Agar 10 minute mein theek na ho ya behosh feel ho, toh doctor ko bulaayen ya 108 par call karen."),

    ("symptom_check_dizziness", "simple_actionable", "medical", "general",
     "I feel dizzy when I stand up",
     "Dizziness when standing is usually low blood pressure (orthostatic hypotension). Stand up slowly, hold support. Drink water and eat something small. If dizziness is frequent, check your BP. If you feel like fainting or have chest pain with dizziness, seek immediate medical help."),

    ("symptom_check_dizziness", "standard", "medical", "general",
     "I feel dizzy after waking up",
     "Morning dizziness can result from dehydration, low blood sugar, inner ear issues, or low blood pressure. Sit up slowly before standing. Drink water first thing in the morning. If accompanied by nausea, hearing loss, or tinnitus, consult an ENT specialist."),

    # ══════════ SLEEP ══════════
    ("sleep_query", "very_simple", "medical", "elder",
     "mujhe neend nahi aati",
     "Raat ko neend ke liye: phone aur TV sone se 1 ghante pehle band kar den. Garam doodh piyen. Ek hi waqt par soyen rozana. Agar 2 hafte tak neend na aaye, toh doctor se milein."),

    ("sleep_query", "simple_actionable", "medical", "general",
     "I cannot sleep at night",
     "For better sleep: avoid screens 1 hour before bed, sleep at the same time every night, avoid coffee/tea after 5 PM, keep your room dark and cool. Exercise during the day helps. If insomnia persists more than 2 weeks, consult a doctor."),

    ("sleep_query", "standard", "medical", "general",
     "I have insomnia for weeks",
     "Chronic insomnia (over 3 weeks) needs proper evaluation. Practice sleep hygiene: fixed sleep schedule, dark cool room, no caffeine after 2 PM, no screens before bed. Cognitive Behavioral Therapy for Insomnia (CBT-I) is more effective than medication long-term. Consult a doctor if lifestyle changes don't help."),

    # ══════════ COUGH ══════════
    ("symptom_check_cough", "very_simple", "medical", "elder",
     "khansi nahi ruk rahi",
     "Khansi ke liye garam paani mein adrak aur shahad mila kar piyen. Steam len. Thanda paani aur cold drinks bilkul na len. Agar khansi 1 hafte se zyada ho ya khoon aaye, toh doctor ke paas jayen."),

    ("symptom_check_cough", "simple_actionable", "medical", "general",
     "I have bad cough and cold",
     "For cough and cold: drink warm water, ginger-honey tea, and take steam inhalation twice daily. Avoid cold drinks and AC. Take antihistamine for runny nose. If cough lasts more than 7 days, produces blood, or comes with high fever, see a doctor immediately."),

    ("symptom_check_cough", "standard", "medical", "general",
     "persistent cough for 2 weeks",
     "Cough lasting more than 2 weeks requires investigation. Common causes: post-viral, GERD, allergic rhinitis, or TB. Investigate with chest X-ray if needed. Avoid smoke exposure. Do not self-medicate with antibiotics — viral coughs don't need them. Consult a doctor for diagnosis."),

    # ══════════ BREATHING ══════════
    ("symptom_check_breathing", "very_simple", "medical", "elder",
     "mujhe sans lene mein takleef hai",
     "Sans lene mein takleef ho rahi hai — yeh serious hai. Abhi seedhe baith jayen, aage jhuk jayen thoda. Ghabrane ki koshish na karen. Agar breathing bahut mushkil ho rahi hai, abhi 108 par call karen."),

    ("symptom_check_breathing", "simple_actionable", "medical", "general",
     "I cannot breathe properly",
     "Difficulty breathing needs immediate attention. Sit upright, loosen tight clothing, and try to breathe slowly and deeply. If you have an inhaler, use it. If breathing difficulty is severe, getting worse, or with chest pain, call 108 immediately — do not wait."),

    ("symptom_check_breathing", "standard", "medical", "general",
     "shortness of breath on climbing stairs",
     "Shortness of breath on exertion can indicate heart failure, anemia, asthma, or COPD. Track when it occurs. Consult a doctor for a proper evaluation including ECG, blood tests, and spirometry. Do not ignore progressive breathlessness."),

    # ══════════ BLOOD PRESSURE ══════════
    ("blood_pressure_query", "very_simple", "medical", "elder",
     "blood pressure high hai",
     "BP zyada hai toh: namak kam khayen, chinta mat karen, thoda aaraaam karen aur medicine time par lein. Agar BP 160 se zyada ho ya sar mein bahut dard ho, toh aaj hi doctor ko dikhaayen."),

    ("blood_pressure_query", "simple_actionable", "medical", "general",
     "I have high blood pressure",
     "For high BP: reduce salt intake, eat more vegetables and fruits, walk 30 minutes daily, avoid stress, quit smoking if applicable, and take prescribed medicine regularly. Check BP every week. If BP is above 160/100 consistently, consult your doctor for medication adjustment."),

    ("blood_pressure_query", "standard", "medical", "general",
     "my blood pressure is not controlled",
     "Uncontrolled hypertension increases risk of stroke and heart attack. Follow DASH diet (low sodium, high potassium), exercise regularly, manage stress, and take medication as prescribed without skipping. Monitor BP at home daily. Discuss medication adjustment with your doctor if BP stays above 140/90."),

    # ══════════ DIABETES ══════════
    ("diabetes_query", "very_simple", "medical", "elder",
     "sugar badh gayi hai meri",
     "Sugar control ke liye: meethi cheezein aur maida bilkul mat khayen. Roz 30 minute chalen. Khana thoda thoda baar baar khayen. Apni sugar har hafte check karen aur dawai time par len."),

    ("diabetes_query", "simple_actionable", "medical", "general",
     "my blood sugar is high",
     "For high blood sugar: avoid white rice, sugar, sweet drinks, and maida. Eat small meals every 3-4 hours. Walk for 30 minutes after meals. Drink water instead of juice. Take prescribed medicines on time. Check fasting blood sugar weekly and HbA1c every 3 months."),

    ("diabetes_query", "standard", "medical", "general",
     "diabetes management advice",
     "Effective diabetes management requires: maintaining HbA1c below 7%, following a low glycemic index diet, exercising 150 mins/week, monitoring blood glucose regularly, taking medications as prescribed, and attending regular check-ups. Watch for complications: vision changes, foot numbness, kidney issues."),

    # ══════════ BODY PAIN / LEGS / BACK ══════════
    ("symptom_check_body_pain", "very_simple", "medical", "elder",
     "my legs are paining",
     "Pair ke dard ke liye thodi der lete jayen aur pair thoda upar rakhen. Garam paani se sekan karen. Thodi der baad thoda chalten. Agar dard bahut tez ho ya sujan ho, toh doctor se milein."),

    ("symptom_check_body_pain", "simple_actionable", "medical", "general",
     "I have leg pain and body ache",
     "For leg pain: rest the affected leg, apply warm compress for 15 minutes. Light stretching can help with muscle pain. Stay hydrated. If pain is after walking and goes away with rest, it could be a circulation issue — consult a doctor. If sudden severe leg pain with swelling, seek emergency care (possible clot)."),

    ("symptom_check_body_pain", "standard", "medical", "general",
     "severe back pain lower",
     "Lower back pain is usually muscular. Apply heat, do gentle stretching, avoid heavy lifting. Take ibuprofen or paracetamol for pain relief. If pain radiates down the leg (sciatica), is accompanied by bladder issues, or follows an injury, consult a doctor for imaging and proper diagnosis."),

    # ══════════ WEAKNESS / FATIGUE ══════════
    ("symptom_check_fatigue", "very_simple", "medical", "elder",
     "mujhe bahut kamzori lagti hai",
     "Kamzori ke liye: achha khana khayen jaise daal, sabzi, anda. Zyada paani piyen. Raat ko 7-8 ghante soyen. Agar kamzori zyada ho ya bhook na lage, toh doctor se milein."),

    ("symptom_check_fatigue", "simple_actionable", "medical", "general",
     "I feel very tired all day",
     "Constant fatigue can be from: poor sleep, anemia, thyroid issues, or vitamin deficiency. Get 7-8 hours of sleep. Eat iron-rich foods (spinach, lentils, eggs). Check hemoglobin and thyroid levels with a blood test. Avoid excessive caffeine. If fatigue is severe and persistent, see a doctor."),

    ("symptom_check_fatigue", "standard", "medical", "general",
     "extreme fatigue and weakness",
     "Persistent fatigue warrants investigation for: anemia (CBC test), thyroid dysfunction (TSH test), diabetes, depression, or sleep disorders. Rule out iron/B12 deficiency. Maintain regular sleep schedule, balanced diet, and moderate exercise. Consult a physician if fatigue impacts daily functioning."),

    # ══════════ NAUSEA / VOMITING ══════════
    ("symptom_check_nausea", "very_simple", "medical", "elder",
     "mujhe ulti aa rahi hai",
     "Ulti ho rahi hai toh kuch mat khayen 1-2 ghante. Dheere dheere thoda thoda paani piyen. Lete rahen. Agar ulti ruk nahi rahi ya pet mein bahut dard ho toh doctor ko bulaayen."),

    ("symptom_check_nausea", "simple_actionable", "medical", "general",
     "I am feeling nauseous",
     "For nausea: stop eating solid food temporarily. Sip on cold water or ginger tea slowly. Rest and avoid strong smells. ORS (oral rehydration solution) helps if vomiting. If nausea/vomiting persists more than 24 hours, comes with severe pain, or with blood, see a doctor immediately."),

    # ══════════ SWELLING ══════════
    ("symptom_check_swelling", "very_simple", "medical", "elder",
     "mere pair sujan gaye hain",
     "Pair ki sujan ke liye: pair upar karke lete jayen — takia rakhein pair ke neeche. Zyada paani piyen. Namak kam khayen. Agar sujan dono pair mein ho aur saans lene mein takleef ho, toh aaj hi doctor ko dikhaayen."),

    ("symptom_check_swelling", "simple_actionable", "medical", "general",
     "my feet are swollen",
     "Foot swelling: elevate feet above heart level when resting. Reduce salt intake. Walk a little to improve circulation. If swelling is in both legs with shortness of breath, it can indicate heart or kidney issue — see a doctor promptly. Sudden swelling in one leg could be a blood clot — seek emergency care."),

    # ══════════ STOMACH ══════════
    ("symptom_check_stomach", "very_simple", "medical", "elder",
     "pet mein dard ho raha hai",
     "Pet dard ke liye: thodi der lete rahen. Garam paani ka botla pet par rakhein. Kuch mat khayen abhi. Agar dard bahut tez ho, bukhaar bhi ho, ya toilet mein khoon aaye toh doctor ke paas jayen."),

    ("symptom_check_stomach", "simple_actionable", "medical", "general",
     "I have stomach pain after eating",
     "Stomach pain after eating is often acidity or gastritis. Avoid spicy, oily food. Eat slowly and in small portions. Antacids help for immediate relief. Avoid lying down right after eating. If pain is severe, sharp, or comes with vomiting or fever, see a doctor."),

    # ══════════ EYES ══════════
    ("symptom_check_eyes", "very_simple", "medical", "elder",
     "meri aankhen dukh rahi hain",
     "Aankhen dard kar rahi hain toh paani se dho len. Screen se door rahen kuch ghante. Agar aankh laal ho, soojan ho, ya dhundhla dikhne lage, toh aaj hi doctor ke paas jayen."),

    ("symptom_check_eyes", "simple_actionable", "medical", "general",
     "my eyes are red and painful",
     "Red, painful eyes can be conjunctivitis (eye infection), eye strain, or injury. Wash hands before touching eyes. Apply cold compress for 10 minutes. Avoid rubbing. If discharge, severe pain, vision changes, or sensitivity to light, see an eye doctor today — do not delay."),

    # ══════════ AGRICULTURE ══════════
    ("crop_disease", "very_simple", "medical", "farmer",
     "wheat crop turning yellow",
     "Gehu peela ho raha hai — yeh nitrogen ki kami ya paani zyada hone ki wajah se ho sakta hai. Pehle dekhein khet mein paani jama toh nahi. Agar mitti theek hai toh ek bori urea daal den per acre. Agar peela failta rahe toh Krishi Kendra jayen."),

    ("crop_disease", "simple_actionable", "agriculture", "farmer",
     "rice crop leaves are drying",
     "Drying rice leaves can mean: water stress (check irrigation), blast disease (fungal), or nutrient deficiency. Check soil moisture first. If leaves show brown spots with yellow border, it is rice blast — spray tricyclazole fungicide. Contact your Krishi Kendra for exact advice and free soil testing."),

    ("crop_disease", "standard", "agriculture", "farmer",
     "crop disease identification",
     "Crop disease diagnosis requires checking: leaf symptoms (spots, yellowing, wilting), stem condition, soil moisture, and recent weather. Common diseases: powdery mildew (white powder on leaves), rust (orange/brown pustules), and blast (brown lesions). Use the Kisan Suvidha app or consult Krishi Vigyan Kendra for crop-specific diagnosis and treatment."),

    ("fertilizer_advice", "very_simple", "agriculture", "farmer",
     "aaj khad dalni chahiye ya nahi",
     "Khad dalne se pehle: agar barish aane wali hai toh mat dalen — beh jaayegi. Barish ke baad ki ek din baad dalen. Urea shaam ko dalen, subah nahi. Apni fasal ki umra dekhen — sahi waqt par khad dena zaroori hai."),

    ("fertilizer_advice", "simple_actionable", "agriculture", "farmer",
     "should i add fertilizer today",
     "Before applying fertilizer: check weather (no rain expected for next 24 hours). For wheat at 3-4 weeks: apply urea (1 bag/acre). For rice at tillering stage: apply DAP. Apply in the evening, not morning. Do a soil test at Krishi Kendra for exact NPK requirement. Never over-fertilize — it burns roots."),

    ("fertilizer_advice", "standard", "agriculture", "farmer",
     "which fertilizer is best for wheat",
     "For wheat, recommended fertilizer schedule: at sowing — DAP (50 kg/acre) + MOP (20 kg/acre). At 3-4 weeks after sowing — Urea (first dose, 30 kg/acre). At tillering (6-8 weeks) — Urea (second dose, 30 kg/acre). Always conduct soil testing for precise NPK requirements. Excess nitrogen causes lodging and reduces grain quality."),

    ("irrigation_advice", "very_simple", "agriculture", "farmer",
     "Aaj pani dena chahiye khet mein",
     "Pani dene se pehle mitti ko haath se dabaakar dekhen — agar mitti chipke toh pani ki zaroorat nahi. Agar mitti sukhti lag rahi ho toh subah ya shaam ko pani den. Dopahar mein pani dene se bachein — zyada vaashpikaran hota hai."),

    ("irrigation_advice", "simple_actionable", "agriculture", "farmer",
     "soil is very dry what to do",
     "For dry soil: irrigate immediately in the evening or early morning. Avoid irrigation in the afternoon heat. After irrigation, do not add fertilizer for 1 day. Apply mulch (dry leaves/hay) to retain soil moisture. For drip irrigation, run it for 2-3 hours in the morning. Check weather before irrigating to avoid waterlogging from rain."),

    ("rain_forecast", "very_simple", "agriculture", "farmer",
     "barish kab hogi mere gaon mein",
     "Aapke gaon ki barish jaanne ke liye Meghdoot app download karen — yeh free hai aur village level forecast deta hai. Ya phir Kisan Suvidha app use karen. Dono apps par government ki taraf se bilkul sahi local weather milta hai."),

    ("rain_forecast", "simple_actionable", "agriculture", "farmer",
     "barish kab hogi",
     "For accurate local rain forecast: download Meghdoot app (by ICAR/IMD — free). Enter your village/block for hyperlocal forecasts. Alternatively, check Kisan Suvidha app or IMD website (mausam.imd.gov.in). Check forecast before applying fertilizer, pesticide, or planning harvest."),

    ("pest_control_advice", "very_simple", "agriculture", "farmer",
     "keeda lag gaya hai fasal mein",
     "Fasal mein keeda laga hai: pehle neem ka paani spray karen — 5 litre mein 50ml neem oil milaakar. Agar keeda zyada ho toh apne Krishi Kendra jayen aur keede ka naam bataayen — sahi dawai lenge. Galat dawai se fasal kharab ho sakti hai."),

    ("pest_control_advice", "simple_actionable", "agriculture", "farmer",
     "cotton crop has white insects",
     "White insects on cotton are likely whitefly or mealy bug. For whitefly: spray imidacloprid (0.5ml/litre water) in evening. For mealy bug: spray chlorpyrifos. Use yellow sticky traps to monitor pest levels. Avoid spraying in flowering stage. Contact Krishi Kendra for exact dosage and free pest identification."),

    ("harvest_timing", "very_simple", "agriculture", "farmer",
     "when should i harvest wheat",
     "Gehu katne ka sahi waqt: dana sakht ho jaaye aur sona rang aa jaaye. Pouda aur pattiyaan sukh jaayein. Agar mausam kharab hone wala ho toh jaldi kaat len. Zyada pakne se dana kharab ho jaata hai."),

    ("harvest_timing", "simple_actionable", "agriculture", "farmer",
     "how to know when crop is ready",
     "Harvest signs for wheat: grain is hard (not doughy), golden/amber color, leaves are dry and straw-colored, moisture content is below 14%. Harvest within 7-10 days of maturity. If rain is expected, harvest early to avoid sprouting. Use a moisture meter for accuracy. Delayed harvest leads to shattering and bird losses."),

    # ══════════ GOVERNMENT SCHEMES ══════════
    ("govt_scheme_query", "very_simple", "agriculture", "farmer",
     "PM kisan yojana ke liye kaise apply kare",
     "PM Kisan ke liye: pmkisan.gov.in website par jayen ya apne nazdiki Common Service Centre (CSC) par jayen. Aadhar card, bank account aur khasra number saath le jayen. Registration free hai. Har 4 mahine mein 2000 rupaye milenge."),

    ("govt_scheme_query", "simple_actionable", "agriculture", "farmer",
     "kisan credit card kaise milega",
     "For Kisan Credit Card (KCC): visit your nearest bank branch (SBI, PNB, or cooperative bank) with: Aadhaar, land records (khasra/khatauni), passport photo, and bank passbook. Fill Form A. KCC gives crop loan at 4% interest for up to 3 lakhs. PM Kisan beneficiaries get faster approval."),

    # ══════════ GREETINGS ══════════
    ("greeting", "very_simple", "general", "elder",
     "namaste",
     "Namaste! Main MITRA hun. Aap apni sehat ke baare mein ya khet ke baare mein kuch bhi poochh sakte hain. Kya takleef hai aapko?"),

    ("greeting", "simple_actionable", "general", "general",
     "hi how are you",
     "Hi! I am MITRA, your AI health and farming assistant by Victorraj. I can help with health symptoms, farming advice, and general wellness. What would you like help with today?"),

    ("greeting", "standard", "general", "general",
     "hello good morning",
     "Good day! I am MITRA — here to help with medical guidance, agriculture advice, and general wellness. Just describe your problem in simple words and I will help you."),

    # ══════════ STRESS / MENTAL HEALTH ══════════
    ("wellness_stress", "very_simple", "general", "elder",
     "bahut tension hai",
     "Tension aur chinta ke liye: 5 minute ke liye gehri saansen len. Apne kisi priye se baat karen. Thodi der bahar chalen. Agar tension bahut zyada ho aur roz ho, toh doctor se baat karen — yeh bhi ek bimari hai, isme sharm nahi hai."),

    ("wellness_stress", "simple_actionable", "general", "general",
     "I feel stressed and anxious",
     "For stress and anxiety: take 10 deep slow breaths right now. Go for a 15-minute walk. Talk to a friend or family member. Write down what is worrying you. Reduce caffeine. If anxiety is persistent, severe, or affecting daily life, consult a doctor or a counselor — mental health is as important as physical health."),

    ("wellness_stress", "standard", "general", "general",
     "I have depression and mental health issues",
     "Mental health struggles are real and treatable. For stress and depression: maintain a daily routine, get regular exercise, talk to someone you trust, and limit social media. Seek professional help from a psychologist or psychiatrist. In India, iCall (9152987821) and Vandrevala Foundation (1860-2662-345) are free helplines available 24/7."),

    # ══════════ DIET / NUTRITION ══════════
    ("wellness_diet", "very_simple", "general", "elder",
     "kya khana chahiye sehat ke liye",
     "Sehat ke liye: roz daal, sabzi, roti khayen. Meetha aur tel kam karen. Khana thoda thoda baar baar khayen. Paani khub piyen — 8 gilaas roz. Baahar ka khana avoid karen."),

    ("wellness_diet", "simple_actionable", "general", "general",
     "what food is good for health",
     "For a healthy diet: eat more vegetables (at least 3 cups daily), whole grains (brown rice, roti), dal/lentils for protein, and fruits. Reduce sugar, salt, and deep-fried food. Drink 8-10 glasses of water daily. Avoid packaged/processed food. Eat smaller portions 4-5 times a day instead of 2 large meals."),

    ("wellness_diet", "standard", "general", "general",
     "what should diabetic person eat",
     "For diabetics: choose low glycemic index foods — oats, barley, legumes, non-starchy vegetables. Avoid sugar, white rice, refined flour, fruit juices, and sweetened drinks. Eat fixed small meals every 3-4 hours. Include protein in every meal (eggs, dal, paneer). Check blood sugar 2 hours after meals to understand food impact."),

    # ══════════ EXERCISE / FITNESS ══════════
    ("wellness_exercise", "very_simple", "general", "elder",
     "exercise kaise karein bade log",
     "Bade logo ke liye best exercise: rozana 30 minute ki sair (walking). Ghar par yogasanas karen jaise tadasana aur sukhasana. Seediyan chadhna bhi accha vyayam hai. Zyada thakane wali kasrat mat karen — dheere dheere badhaayen."),

    ("wellness_exercise", "simple_actionable", "general", "general",
     "how to start exercising",
     "Start exercising gradually: begin with 15-minute walks daily, then increase to 30 minutes. Add simple stretching in the morning. Try yoga 3 times/week — free videos are on YouTube. Aim for 150 minutes of moderate exercise per week. Drink water before/after. Do not exercise on a full stomach. Consistency matters more than intensity."),

    ("wellness_exercise", "standard", "general", "general",
     "exercise routine for weight loss",
     "For weight loss: combine cardio (walk, jog, cycle) 5 days/week with strength training 2-3 times/week. Aim for 300 minutes of moderate activity weekly. Diet is 70% of weight loss — reduce calorie intake by avoiding sugar and fried food. Track progress weekly. Lose weight gradually (0.5kg/week) to preserve muscle mass."),

    # ══════════ GENERAL MEDICAL FALLBACK ══════════
    ("general_medical", "very_simple", "medical", "elder",
     "mujhe theek nahi lag raha",
     "Aapko achha nahi lag raha — kya takleef ho rahi hai? Mujhe bataayen. Main aapki madad karna chahta hun. Agar koi dard ho, chakkar ho, ya saans mein takleef ho, toh seedha bataayen."),

    ("general_medical", "simple_actionable", "medical", "general",
     "i am not feeling well",
     "I am sorry you are not feeling well. Could you tell me more about your symptoms? For example: Do you have fever, pain, dizziness, or breathing difficulty? The more you tell me, the better I can help. For any serious emergency, call 108 immediately."),

    ("general_medical", "standard", "medical", "general",
     "I have some health issue",
     "I understand you have a health concern. Please describe your specific symptoms — location of pain, how long it has been, if it is getting worse. This will help me give you accurate guidance. Always consult a qualified doctor for diagnosis and treatment. MITRA provides information support, not medical prescription."),

    # ══════════ GENERAL AGRICULTURE FALLBACK ══════════
    ("general_agriculture", "very_simple", "agriculture", "farmer",
     "kheti mein koi samasya hai",
     "Khet mein kya masla aa raha hai? Fasal ka rang, keeda, pani, ya kuch aur? Mujhe bataayen — main poori madad karunga. Aap Kisan Suvidha app bhi dekh sakte hain ya nazdiki Krishi Kendra jayen."),

    ("general_agriculture", "simple_actionable", "agriculture", "farmer",
     "my crop is having some problem",
     "To help you better, please tell me: which crop, what does it look like (color, spots, wilting), how many days old, and recent weather. For immediate expert help, contact your nearest Krishi Kendra (agricultural extension center) — the service is free. You can also use the Kisan Suvidha app for crop advice."),

    # ══════════ GENERAL FALLBACK ══════════
    ("general_query", "very_simple", "general", "elder",
     "mujhe kuch poochna tha",
     "Ji zaroor! Aap kuch bhi poochh sakte hain. Sehat ke baare mein, khet ke baare mein, ya koi aur baat ho. Main yahaan hun aapki madad ke liye."),

    ("general_query", "simple_actionable", "general", "general",
     "how to increase crop yield",
     "To increase crop yield: do soil testing at Krishi Kendra (free). Use certified seeds. Apply balanced fertilizers (NPK as per soil test). Use drip irrigation to save water. Follow Integrated Pest Management (IPM). Attend local Kisan Mela for free training. Contact your Krishi Vigyan Kendra for crop-specific advice."),

    ("general_query", "standard", "general", "general",
     "what can you help with",
     "I am MITRA — your intelligent AI assistant for health and farming, created by Victorraj. I can help with: medical symptoms (chest pain, fever, diabetes, BP), farming advice (crop disease, fertilizer, irrigation, weather), government schemes (PM Kisan, KCC), and general wellness (diet, exercise, stress). Just ask in simple words!"),
]


def seed():
    print("="*60)
    print("  MITRA Knowledge Seeder")
    print("  Clearing bad responses, loading verified answers...")
    print("="*60)

    # Reset knowledge base completely
    fresh_data = {
        "entries": [],
        "stats": {"total_queries": 0, "intents_seen": {}}
    }

    entry_id = 1
    for (intent, complexity, domain, user_type, query, response) in SEED_DATA:
        entry = {
            "id": entry_id,
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "intent": intent,
            "complexity": complexity,
            "domain": domain,
            "user_type": user_type,
            "response": response,
            "quality_score": 5,  # hand-crafted = perfect score
        }
        fresh_data["entries"].append(entry)
        fresh_data["stats"]["total_queries"] += 1
        fresh_data["stats"]["intents_seen"][intent] = \
            fresh_data["stats"]["intents_seen"].get(intent, 0) + 1
        entry_id += 1
        print(f"  [OK] {intent} / {complexity} / {user_type}")

    with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
        json.dump(fresh_data, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"  SEEDING COMPLETE")
    print(f"  {len(SEED_DATA)} verified responses loaded")
    print(f"  {len(fresh_data['stats']['intents_seen'])} intents covered")
    print(f"  Knowledge file: mitra_knowledge.json")
    print(f"{'='*60}")
    print("\nRun: python run_mitra.py")


if __name__ == "__main__":
    seed()
