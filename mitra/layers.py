"""
MITRA Algorithm — Multi Intent Translation & Routing Algorithm
Created by: Victorraj

The 5 core layers of MITRA:
  Layer 1: WHO Detection
  Layer 2: WHAT Understanding
  Layer 3: HOW Planning
  Layer 4: LEARN & Adapt
  Layer 5: ROUTE & Deliver
"""

import re
from datetime import datetime


# ─────────────────────────────────────────────
# LAYER 1: WHO Detection
# Detects user type, language, urgency
# ─────────────────────────────────────────────
class WhoDetector:
    MEDICAL_KEYWORDS = [
        "dard", "pain", "seena", "chest", "bukhar", "fever", "sir dard",
        "headache", "ulti", "vomit", "blood", "khoon", "injury", "chot",
        "breathing", "sans", "sugar", "bp", "pressure", "heart",
        # NEW: added from testing
        "dizzy", "dizziness", "chakkar", "hurts", "hurt", "ache", "aching",
        "neend", "sleep", "nahi so", "tired", "weak", "kamzori", "thakan",
        "nausea", "ji machal", "swelling", "sujan", "rash", "khujli", "itching",
        "cough", "khansi", "cold", "zukam", "saans", "breathless"
    ]
    FARM_KEYWORDS = [
        "khet", "fasal", "crop", "bijli", "barish", "rain", "water", "pani",
        "soil", "mitti", "wheat", "gehu", "rice", "chawal", "fertilizer",
        "khad", "pest", "keeda", "harvest", "katai", "sow", "bona",
        # NEW: added from testing
        "yellow", "peela", "dry", "sukha", "wilting", "murjha", "growth",
        "seeds", "beej", "irrigation", "sinchai", "field", "plant", "paudha"
    ]
    URGENT_KEYWORDS = [
        "emergency", "urgent", "abhi", "immediately", "help", "madad",
        "ambulance", "108", "dying", "mar", "unconscious", "behosh",
        # NEW
        "serious", "bad", "very bad", "critical", "not breathing", "faint"
    ]

    def detect(self, query: str, user_profile: dict) -> dict:
        q = query.lower()

        # Detect domain
        is_medical = any(kw in q for kw in self.MEDICAL_KEYWORDS)
        is_farm = any(kw in q for kw in self.FARM_KEYWORDS)
        is_urgent = any(kw in q for kw in self.URGENT_KEYWORDS)

        # Detect language (simple heuristic)
        hindi_chars = len(re.findall(r'[\u0900-\u097F]', query))
        language = "hindi" if hindi_chars > 0 else "english"

        # Detect user type from profile
        user_type = user_profile.get("type", "general")  # elder / farmer / student / general

        return {
            "user_type": user_type,
            "language": language,
            "domain": "medical" if is_medical else ("agriculture" if is_farm else "general"),
            "is_urgent": is_urgent,
        }


# ─────────────────────────────────────────────
# LAYER 2: WHAT Understanding
# Translates vague query → precise intent
# ─────────────────────────────────────────────
class WhatUnderstanding:
    INTENT_MAP = {
        # ── Medical: Cardiac ──
        "chest pain": "symptom_check_cardiac",
        "chest hurts": "symptom_check_cardiac",
        "chest hurt": "symptom_check_cardiac",
        "seene mein dard": "symptom_check_cardiac",
        "heart pain": "symptom_check_cardiac",
        "heart attack": "symptom_check_cardiac",
        "left arm pain": "symptom_check_cardiac",
        "chest tightness": "symptom_check_cardiac",

        # ── Medical: Headache ──
        "sir dard": "symptom_check_headache",
        "headache": "symptom_check_headache",
        "head pain": "symptom_check_headache",
        "head ache": "symptom_check_headache",
        "sar dard": "symptom_check_headache",
        "migraine": "symptom_check_headache",

        # ── Medical: Fever ──
        "bukhar": "symptom_check_fever",
        "fever": "symptom_check_fever",
        "temperature": "symptom_check_fever",
        "tap hai": "symptom_check_fever",

        # ── Medical: Dizziness ──
        "dizzy": "symptom_check_dizziness",
        "dizziness": "symptom_check_dizziness",
        "chakkar": "symptom_check_dizziness",
        "feel dizzy": "symptom_check_dizziness",
        "aa rahe hain": "symptom_check_dizziness",

        # ── Medical: Sleep ──
        "neend nahi": "sleep_query",
        "can't sleep": "sleep_query",
        "cannot sleep": "sleep_query",
        "nahi so": "sleep_query",
        "insomnia": "sleep_query",
        "neend": "sleep_query",
        "sleep problem": "sleep_query",

        # ── Medical: Diabetes ──
        "sugar": "diabetes_query",
        "diabetes": "diabetes_query",
        "blood sugar": "diabetes_query",
        "sugar badh": "diabetes_query",

        # ── Medical: Blood Pressure ──
        "bp": "blood_pressure_query",
        "blood pressure": "blood_pressure_query",
        "hypertension": "blood_pressure_query",
        "pressure high": "blood_pressure_query",

        # ── Medical: Cough / Cold ──
        "khansi": "symptom_check_cough",
        "cough": "symptom_check_cough",
        "zukam": "symptom_check_cough",
        "sore throat": "symptom_check_cough",
        "throat pain": "symptom_check_cough",
        "cold and cough": "symptom_check_cough",

        # ── Medical: Breathing ──
        "breathing": "symptom_check_breathing",
        "sans": "symptom_check_breathing",
        "breathless": "symptom_check_breathing",
        "cannot breathe": "symptom_check_breathing",
        "nahi breathe": "symptom_check_breathing",
        "shortness of breath": "symptom_check_breathing",
        "saans lene": "symptom_check_breathing",
        "saans nahi": "symptom_check_breathing",

        # ── Medical: Body / Leg / Back Pain ──
        "legs are paining": "symptom_check_body_pain",
        "leg pain": "symptom_check_body_pain",
        "pair dard": "symptom_check_body_pain",
        "pair mein dard": "symptom_check_body_pain",
        "body ache": "symptom_check_body_pain",
        "body pain": "symptom_check_body_pain",
        "back pain": "symptom_check_body_pain",
        "kamar dard": "symptom_check_body_pain",
        "joint pain": "symptom_check_body_pain",
        "knee pain": "symptom_check_body_pain",
        "muscle pain": "symptom_check_body_pain",
        "are paining": "symptom_check_body_pain",
        "paining": "symptom_check_body_pain",

        # ── Medical: Fatigue / Weakness ──
        "kamzori": "symptom_check_fatigue",
        "weak": "symptom_check_fatigue",
        "tired": "symptom_check_fatigue",
        "fatigue": "symptom_check_fatigue",
        "thakaan": "symptom_check_fatigue",
        "no energy": "symptom_check_fatigue",
        "always tired": "symptom_check_fatigue",

        # ── Medical: Nausea / Vomiting ──
        "ulti": "symptom_check_nausea",
        "vomit": "symptom_check_nausea",
        "nausea": "symptom_check_nausea",
        "nauseous": "symptom_check_nausea",
        "feel like vomiting": "symptom_check_nausea",
        "ji machal": "symptom_check_nausea",

        # ── Medical: Swelling ──
        "sujan": "symptom_check_swelling",
        "swollen": "symptom_check_swelling",
        "swelling": "symptom_check_swelling",
        "pair sujan": "symptom_check_swelling",
        "feet swollen": "symptom_check_swelling",

        # ── Medical: Stomach ──
        "pet mein dard": "symptom_check_stomach",
        "stomach pain": "symptom_check_stomach",
        "stomach ache": "symptom_check_stomach",
        "abdominal pain": "symptom_check_stomach",
        "pet dard": "symptom_check_stomach",
        "acidity": "symptom_check_stomach",

        # ── Medical: Eyes ──
        "aankh": "symptom_check_eyes",
        "aankhen": "symptom_check_eyes",
        "eye pain": "symptom_check_eyes",
        "eyes red": "symptom_check_eyes",
        "red eyes": "symptom_check_eyes",
        "eye strain": "symptom_check_eyes",
        "blurry vision": "symptom_check_eyes",

        # ── Agriculture ──
        "pani dena": "irrigation_advice",
        "water crops": "irrigation_advice",
        "water my crop": "irrigation_advice",
        "sinchai": "irrigation_advice",
        "soil dry": "irrigation_advice",
        "barish": "rain_forecast",
        "rain": "rain_forecast",
        "barish kab": "rain_forecast",
        "mausam": "rain_forecast",
        "keeda": "pest_control_advice",
        "pest": "pest_control_advice",
        "insect": "pest_control_advice",
        "fertilizer": "fertilizer_advice",
        "khad": "fertilizer_advice",
        "fertiliser": "fertilizer_advice",
        "urea": "fertilizer_advice",
        "harvest": "harvest_timing",
        "katai": "harvest_timing",
        "ready to harvest": "harvest_timing",
        "yellow": "crop_disease",
        "peela": "crop_disease",
        "turning yellow": "crop_disease",
        "leaves yellow": "crop_disease",
        "crop dying": "crop_disease",
        "wilting": "crop_disease",
        "murjha": "crop_disease",
        "dry crop": "crop_disease",
        "bimari": "crop_disease",

        # ── Government Schemes ──
        "pm kisan": "govt_scheme_query",
        "kisan yojana": "govt_scheme_query",
        "kisan credit": "govt_scheme_query",
        "crop insurance": "govt_scheme_query",
        "fasal bima": "govt_scheme_query",
        "government scheme": "govt_scheme_query",
        "sarkar yojana": "govt_scheme_query",
        "subsidy": "govt_scheme_query",

        # ── Greetings / Chit-chat ──
        "hi": "greeting",
        "hello": "greeting",
        "namaste": "greeting",
        "namaskar": "greeting",
        "hey": "greeting",
        "good morning": "greeting",
        "good evening": "greeting",
        "how are you": "greeting",
        "kya haal": "greeting",
        "theek ho": "greeting",

        # ── Wellness / Lifestyle ──
        "stress": "wellness_stress",
        "anxiety": "wellness_stress",
        "anxious": "wellness_stress",
        "tension": "wellness_stress",
        "depression": "wellness_stress",
        "mental health": "wellness_stress",
        "angry": "wellness_stress",
        "ghabra": "wellness_stress",
        "worried": "wellness_stress",
        "what to eat": "wellness_diet",
        "what should i eat": "wellness_diet",
        "should i eat": "wellness_diet",
        "diet": "wellness_diet",
        "healthy food": "wellness_diet",
        "khana kya khayen": "wellness_diet",
        "kya khana": "wellness_diet",
        "weight": "wellness_diet",
        "mota": "wellness_diet",
        "food": "wellness_diet",
        "exercise": "wellness_exercise",
        "yoga": "wellness_exercise",
        "walk": "wellness_exercise",
        "vyayam": "wellness_exercise",
        "fit rehna": "wellness_exercise",
        # ── Not feeling well (Hindi) ──
        "theek nahi": "general_medical",
        "achha nahi": "general_medical",
        "not well": "general_medical",
        "not feeling well": "general_medical",
        "bura lag": "general_medical",
    }

    def understand(self, query: str, who_context: dict) -> dict:
        q = query.lower()
        detected_intent = None

        # Try longest phrase first for accuracy
        for phrase in sorted(self.INTENT_MAP.keys(), key=len, reverse=True):
            if phrase in q:
                detected_intent = self.INTENT_MAP[phrase]
                break

        # Domain-aware fallback — avoid always returning the same general_query
        if detected_intent is None:
            domain = who_context["domain"]
            user_type = who_context["user_type"]
            if domain == "medical":
                detected_intent = "general_medical"
            elif domain == "agriculture":
                detected_intent = "general_agriculture"
            else:
                detected_intent = "general_query"

        # Extract key entities
        entities = self._extract_entities(q)

        return {
            "intent": detected_intent,
            "original_query": query,
            "entities": entities,
            "domain": who_context["domain"],
        }

    def _extract_entities(self, query: str) -> dict:
        entities = {}
        # Simple crop detection
        crops = ["wheat", "gehu", "rice", "chawal", "cotton", "kapas", "maize", "makka"]
        for crop in crops:
            if crop in query:
                entities["crop"] = crop
                break
        return entities


# ─────────────────────────────────────────────
# LAYER 3: HOW Planning
# Decides the response plan & complexity level
# ─────────────────────────────────────────────
class HowPlanner:
    def plan(self, who_context: dict, what_context: dict) -> dict:
        user_type = who_context["user_type"]
        is_urgent = who_context["is_urgent"]
        intent = what_context["intent"]
        domain = what_context["domain"]

        # Choose complexity
        if user_type == "elder":
            complexity = "very_simple"
            max_words = 40
        elif user_type == "farmer":
            complexity = "simple_actionable"
            max_words = 60
        else:
            complexity = "standard"
            max_words = 100

        # Choose response source
        if domain == "medical":
            source = "medical_knowledge_base"
        elif domain == "agriculture":
            source = "agriculture_knowledge_base"
        else:
            source = "general_knowledge_base"

        return {
            "complexity": complexity,
            "max_words": max_words,
            "source": source,
            "add_emergency_note": is_urgent or "cardiac" in intent,
            "intent": intent,
            "language": who_context["language"],
        }


# ─────────────────────────────────────────────
# LAYER 4: LEARN & Adapt
# Learns from user history to improve answers
# ─────────────────────────────────────────────
class LearnAdapter:
    def __init__(self):
        self.memory = {}  # user_id → list of past interactions

    def remember(self, user_id: str, query: str, intent: str, response: str):
        if user_id not in self.memory:
            self.memory[user_id] = []
        self.memory[user_id].append({
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "intent": intent,
            "response": response,
        })
        # Keep last 20 interactions only (lightweight)
        self.memory[user_id] = self.memory[user_id][-20:]

    def get_context(self, user_id: str) -> list:
        return self.memory.get(user_id, [])

    def get_frequent_intents(self, user_id: str) -> list:
        history = self.get_context(user_id)
        intents = [h["intent"] for h in history]
        return list(set(intents))


# ─────────────────────────────────────────────
# LAYER 5: ROUTE & Deliver
# Generates the final formatted response
# ─────────────────────────────────────────────
class RouteDeliverer:
    # Simple built-in knowledge base (can connect to real API later)
    RESPONSES = {
        "symptom_check_cardiac": {
            "very_simple": "Chest pain can be serious. Please sit down and rest right now. If pain stays more than 5 minutes, call 108 immediately. Do not ignore this.",
            "simple_actionable": "Chest pain may be a heart-related symptom. Rest immediately, avoid exertion. If pain persists over 5 minutes or spreads to arm/jaw, call emergency 108 now.",
            "standard": "Chest pain can have various causes including cardiac issues, acidity, or muscle strain. Monitor severity. If accompanied by shortness of breath, sweating, or left arm pain, seek emergency help immediately (108).",
        },
        "symptom_check_fever": {
            "very_simple": "You have fever. Drink lots of water. Rest well. If fever is above 103°F, go to doctor today.",
            "simple_actionable": "For fever: drink fluids, rest, take paracetamol if above 101°F. See a doctor if fever stays more than 2 days.",
            "standard": "Fever indicates your body is fighting an infection. Stay hydrated, rest, and monitor temperature. Consult a doctor if fever exceeds 103°F or persists beyond 48 hours.",
        },
        "symptom_check_headache": {
            "very_simple": "Headache may be from stress or dehydration. Drink water and rest in a quiet place. If very bad, see a doctor.",
            "simple_actionable": "Drink water, rest, avoid screen time. Take paracetamol if needed. If headache is sudden and very severe, consult a doctor immediately.",
            "standard": "Headaches can stem from dehydration, stress, or tension. Hydrate, rest, and limit screen exposure. Seek medical advice for severe, sudden, or recurring headaches.",
        },
        "irrigation_advice": {
            "very_simple": "Check if soil is dry before watering. If soil sticks to finger, no need to water today.",
            "simple_actionable": "Water your crop in early morning or evening. Check soil moisture first. Avoid watering if rain is expected in next 6 hours.",
            "standard": "Irrigation should be based on soil moisture levels and crop growth stage. Check weather forecast before scheduling irrigation to avoid waterlogging.",
        },
        "rain_forecast": {
            "very_simple": "I cannot check live rain right now. Check your local weather app or ask nearby farmers.",
            "simple_actionable": "For accurate local rain data, check the Meghdoot app (by ICAR) or Kisan Suvidha app. These give village-level forecasts.",
            "standard": "Real-time hyperlocal rain forecasts are available via IMD, Meghdoot, or Kisan Suvidha apps. These provide district and block-level predictions.",
        },
        "pest_control_advice": {
            "very_simple": "If you see insects on crops, spray neem water first. If problem grows, consult your local Krishi Kendra.",
            "simple_actionable": "Identify the pest type first. Use neem-based spray for mild infestation. For severe cases, contact your local agriculture officer or Krishi Kendra for correct pesticide.",
            "standard": "Integrated Pest Management (IPM) recommends starting with biological controls like neem oil before chemical pesticides. Consult your local Krishi Vigyan Kendra for crop-specific guidance.",
        },
        # NEW RESPONSES added from testing gaps
        "fertilizer_advice": {
            "very_simple": "Do not add fertilizer in very hot or rainy weather. Add urea in evening. Ask your Krishi Kendra for the right amount.",
            "simple_actionable": "Check crop growth stage before adding fertilizer. For wheat: add urea at 3-4 weeks after sowing. Avoid fertilizer before rain. Use soil test for best results.",
            "standard": "Fertilizer application depends on crop type, soil health, and growth stage. Conduct a soil test for NPK levels. Generally, apply nitrogen-based fertilizers in split doses to avoid runoff and maximize uptake.",
        },
        "harvest_timing": {
            "very_simple": "Check if grain is hard and golden color. If yes, harvest now. Do not wait for rain.",
            "simple_actionable": "Wheat is ready when grains are hard, golden, and leaves are dry. Harvest within 7-10 days of maturity to avoid losses. Check moisture content is below 14%.",
            "standard": "Optimal harvest timing depends on crop maturity indicators: grain moisture content, color, and hardness. For wheat, target 12-14% moisture. Delayed harvest increases risk of lodging and bird damage.",
        },
        "crop_disease": {
            "very_simple": "Yellow leaves mean crop is sick. Stop extra watering. Add urea fertilizer. If still yellow, call Krishi Kendra.",
            "simple_actionable": "Yellow leaves in wheat or rice usually means nitrogen deficiency or waterlogging. Check soil drainage first. Apply urea (1 bag/acre) if soil is dry. If yellowing spreads fast, it may be a fungal disease — contact Krishi Kendra.",
            "standard": "Crop yellowing (chlorosis) can result from nitrogen deficiency, waterlogging, fungal infections (e.g., yellow rust in wheat), or pH imbalance. Diagnose by checking: drainage, leaf pattern, and recent rainfall. Apply targeted treatment based on diagnosis.",
        },
        "symptom_check_dizziness": {
            "very_simple": "Feeling dizzy? Sit down right now. Drink water slowly. If dizziness does not stop in 10 minutes, call a doctor.",
            "simple_actionable": "Dizziness can be caused by dehydration, low blood pressure, or low blood sugar. Sit or lie down, drink water or juice. If it continues or you feel like fainting, seek medical help.",
            "standard": "Dizziness may indicate dehydration, orthostatic hypotension, hypoglycemia, or inner ear issues. Assess accompanying symptoms. Persistent or sudden severe dizziness warrants immediate medical evaluation.",
        },
        "sleep_query": {
            "very_simple": "Cannot sleep? Drink warm milk before bed. Keep phone away. Sleep at same time every night. If problem continues, see a doctor.",
            "simple_actionable": "For better sleep: avoid screen time 1 hour before bed, sleep at fixed time, avoid tea/coffee after 5 PM. If insomnia persists more than 2 weeks, consult a doctor.",
            "standard": "Insomnia can be caused by stress, anxiety, poor sleep hygiene, or medical conditions. Practice sleep hygiene: fixed schedule, dark/quiet room, no caffeine after 2 PM. Persistent cases may require medical evaluation.",
        },
        "diabetes_query": {
            "very_simple": "Control sugar by eating less sweet food and rice. Walk 30 minutes daily. Check sugar level regularly. Take medicine on time.",
            "simple_actionable": "For diabetes management: eat small meals, avoid sugar and white rice, walk daily, take prescribed medicines on time, and check blood sugar weekly.",
            "standard": "Diabetes management involves maintaining HbA1c targets, dietary control (low glycemic index foods), regular physical activity, medication adherence, and monitoring for complications. Consult your doctor for personalized guidance.",
        },
        "blood_pressure_query": {
            "very_simple": "High BP is dangerous. Eat less salt. Do not get angry or stressed. Take your medicine daily. Check BP every week.",
            "simple_actionable": "For high BP: reduce salt intake, avoid stress, exercise daily, take prescribed medication. Check BP at least once a week. If BP is above 160/100, see doctor immediately.",
            "standard": "Hypertension management requires lifestyle modifications (DASH diet, regular exercise, smoking cessation) combined with prescribed antihypertensives. Regular monitoring and medication adherence are critical to prevent stroke and cardiac events.",
        },
        "symptom_check_cough": {
            "very_simple": "For cough and cold: drink warm water with honey. Rest well. If cough has blood or lasts more than 1 week, see a doctor.",
            "simple_actionable": "For mild cough/cold: steam inhalation, warm turmeric milk, rest. Take antihistamine if needed. If cough produces blood or is severe with fever, consult a doctor promptly.",
            "standard": "Cough can be viral (most common), bacterial, or allergic. Symptomatic treatment includes hydration, steam, and antihistamines for dry cough. Persistent cough over 3 weeks or with hemoptysis requires medical investigation.",
        },
        "general_query": {
            "very_simple": "I am MITRA, your AI friend. Please tell me your question clearly and I will help you.",
            "simple_actionable": "I am MITRA. Please share more details about what you need help with — health, farming, or something else?",
            "standard": "Hello! I'm MITRA — Multi Intent Translation & Routing Algorithm. I'm here to help you with health, agriculture, or general queries. Please elaborate your question.",
        },
    }

    def deliver(self, plan: dict, what_context: dict) -> str:
        intent = plan["intent"]
        complexity = plan["complexity"]

        # Get response from knowledge base
        intent_responses = self.RESPONSES.get(intent, self.RESPONSES["general_query"])
        response = intent_responses.get(complexity, intent_responses.get("standard", "I am here to help. Please tell me more."))

        # Add emergency note if needed
        if plan.get("add_emergency_note"):
            response += "\n\n*** EMERGENCY: If condition is serious, call 108 immediately. ***"

        return response
