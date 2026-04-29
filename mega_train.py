"""
MITRA Mega Trainer — 100+ Real World Queries
Trains MITRA across all domains, user types, and languages.
Run: python mega_train.py
"""

import time
from mitra.full_engine import MITRAFull

# ─────────────────────────────────────────────────────────────────────────────
# MEGA TRAINING DATASET — 100+ queries across all domains
# Format: (query, user_type)
# ─────────────────────────────────────────────────────────────────────────────
MEGA_DATASET = [

    # ══════════ MEDICAL — ELDER ══════════
    ("my chest hurts bad",                      "elder"),
    ("seene mein dard ho raha hai",             "elder"),
    ("heart mein dard hai",                     "elder"),
    ("i feel pain in my left arm",              "elder"),
    ("mujhe chakkar aa rahe hain",              "elder"),
    ("I feel dizzy when I stand up",            "elder"),
    ("mujhe neend nahi aati",                   "elder"),
    ("i cannot sleep at night",                 "elder"),
    ("bukhar hai 2 din se",                     "elder"),
    ("I have fever since yesterday",            "elder"),
    ("sir dard ho raha hai",                    "elder"),
    ("my head is paining a lot",                "elder"),
    ("meri aankhen dukh rahi hain",             "elder"),
    ("my eyes are red and painful",             "elder"),
    ("khansi nahi ruk rahi",                    "elder"),
    ("I have had cough for 1 week",             "elder"),
    ("mujhe sans lene mein takleef hai",        "elder"),
    ("i cannot breathe properly",               "elder"),
    ("pet mein dard ho raha hai bahut",         "elder"),
    ("I have stomach pain since morning",       "elder"),
    ("mere pair sujan gaye hain",               "elder"),
    ("my feet are very swollen",                "elder"),
    ("mujhe bahut kamzori lagti hai",           "elder"),
    ("i feel weak all the time",                "elder"),
    ("blood pressure high hai",                 "elder"),
    ("my bp is very high today",                "elder"),
    ("sugar badh gayi hai meri",                "elder"),
    ("my diabetes is not controlled",           "elder"),
    ("peshab mein jalan ho rahi hai",           "elder"),
    ("I have burning sensation while urinating","elder"),
    ("mere haath kaanpte hain",                 "elder"),
    ("my hands are shaking",                    "elder"),
    ("mujhe ulti aa rahi hai",                  "elder"),
    ("I am feeling nauseous and vomiting",      "elder"),
    ("meri kamar mein bahut dard hai",          "elder"),
    ("I have severe back pain",                 "elder"),

    # ══════════ MEDICAL — GENERAL ══════════
    ("i feel dizzy after waking up",            "general"),
    ("i have high blood pressure",              "general"),
    ("my blood sugar is high",                  "general"),
    ("i cannot sleep at night",                 "general"),
    ("i feel very tired all day",               "general"),
    ("i have a bad headache",                   "general"),
    ("i have cold and sore throat",             "general"),
    ("my stomach hurts after eating",           "general"),
    ("i have skin rash and itching",            "general"),
    ("i feel anxious and stressed",             "general"),
    ("i have joint pain in knees",              "general"),
    ("my hair is falling a lot",                "general"),
    ("i have eye strain from screen",           "general"),
    ("i feel dehydrated and thirsty",           "general"),
    ("i have mouth ulcers",                     "general"),
    ("i feel chest tightness",                  "general"),
    ("i have lower back pain",                  "general"),
    ("i am gaining weight suddenly",            "general"),
    ("i have irregular periods",                "general"),
    ("i feel shortness of breath on stairs",    "general"),

    # ══════════ EMERGENCY MEDICAL ══════════
    ("chest pain and difficulty breathing emergency","elder"),
    ("someone fainted and is not waking up",    "general"),
    ("I think I am having a heart attack",      "elder"),
    ("very high fever 104 not going down",      "general"),
    ("baby stopped breathing",                  "general"),
    ("someone fell and hit their head",         "general"),
    ("snake bite on leg",                       "farmer"),
    ("severe allergic reaction swollen face",   "general"),

    # ══════════ AGRICULTURE — FARMER ══════════
    ("wheat crop turning yellow",               "farmer"),
    ("should i add fertilizer today",           "farmer"),
    ("barish kab hogi mere gaon mein",          "farmer"),
    ("keeda lag gaya hai fasal mein",           "farmer"),
    ("Aaj pani dena chahiye khet mein",         "farmer"),
    ("when should i harvest wheat",             "farmer"),
    ("rice crop leaves are drying",             "farmer"),
    ("how to increase crop yield",              "farmer"),
    ("soil is very dry what to do",             "farmer"),
    ("my crop is not growing well",             "farmer"),
    ("cotton crop has white insects",           "farmer"),
    ("sugarcane growth is very slow",           "farmer"),
    ("which fertilizer is best for wheat",      "farmer"),
    ("khet mein paani bhar gaya hai",           "farmer"),
    ("my field is waterlogged after rain",      "farmer"),
    ("gehu ki fasal mein bimari aa gayi",       "farmer"),
    ("wheat has fungal disease how to treat",   "farmer"),
    ("how to prepare soil for next season",     "farmer"),
    ("when to sow rice seeds",                  "farmer"),
    ("beej kab bona chahiye",                   "farmer"),
    ("which pesticide for rice crop",           "farmer"),
    ("meri fasal ka rang peela kyun ho raha",   "farmer"),
    ("aaj khad dalni chahiye ya nahi",          "farmer"),
    ("neem spray kaise banate hain",            "farmer"),
    ("how to make organic fertilizer at home",  "farmer"),
    ("my tomato plants are wilting",            "farmer"),
    ("onion crop is not bulbing properly",      "farmer"),
    ("potato crop has brown spots",             "farmer"),
    ("how to protect crop from birds",          "farmer"),
    ("government scheme for farmers 2024",      "farmer"),
    ("PM kisan yojana ke liye kaise apply kare","farmer"),
    ("kisan credit card kaise milega",          "farmer"),
    ("crop insurance kaise kare",               "farmer"),
    ("mandi mein gehu ka bhav kya hai",         "farmer"),
    ("where to sell my crop at best price",     "farmer"),

    # ══════════ GENERAL WELLNESS ══════════
    ("how to stay healthy",                     "general"),
    ("what food is good for high bp",           "general"),
    ("what should a diabetic person eat",       "general"),
    ("how to reduce stress naturally",          "general"),
    ("how much water should i drink daily",     "general"),
    ("how to improve sleep quality",            "general"),
    ("how to lose weight safely",               "general"),
    ("how to improve eyesight",                 "general"),
    ("what vitamins should elderly take",       "elder"),
    ("how to keep joints healthy in old age",   "elder"),
]


def mega_train(model: str = "qwen2.5:0.5b"):
    print("=" * 65)
    print("   MITRA MEGA TRAINER")
    print(f"   Training on {len(MEGA_DATASET)} queries...")
    print("=" * 65)

    mitra = MITRAFull(model=model)

    if not mitra.ollama.is_running():
        print("\n[ERROR] Ollama is not running!")
        print("  Run this in a terminal: ollama serve")
        return

    total   = len(MEGA_DATASET)
    success = 0
    skipped = 0
    failed  = 0

    for i, (query, user_type) in enumerate(MEGA_DATASET, 1):

        # Detect intent for this query
        who   = mitra.who.detect(query, {"type": user_type})
        what  = mitra.what.understand(query, who)
        plan  = mitra.how.plan(who, what)

        # Skip if already in knowledge base
        cached = mitra.knowledge.find_best_match(
            intent=what["intent"],
            complexity=plan["complexity"],
            domain=what["domain"],
            query=query,
        )

        bar   = "#" * int((i / total) * 30)
        pct   = int((i / total) * 100)
        print(f"\r[{bar:<30}] {pct}%  Query {i}/{total}", end="", flush=True)

        if cached:
            skipped += 1
            continue

        # Train MITRA on this query
        response = mitra.ask(
            query=query,
            user_id=f"train_{user_type}",
            user_profile={"type": user_type},
            verbose=False,
        )

        if response and not response.startswith("["):
            success += 1
        else:
            failed += 1

        time.sleep(0.5)

    print(f"\n\n{'='*65}")
    print("   MEGA TRAINING COMPLETE")
    print(f"{'='*65}")
    mitra.get_knowledge_stats()
    print(f"\n  Newly learned  : {success}")
    print(f"  Already known  : {skipped}")
    print(f"  Failed/Errors  : {failed}")
    print(f"\n  MITRA is now trained on {success + skipped} responses!")
    print(f"  Run: python run_mitra.py  to use it.")


if __name__ == "__main__":
    mega_train(model="qwen2.5:0.5b")
