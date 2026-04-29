"""
MITRA 1-Hour Autonomous Self-Training Loop
Fixed version with live disk-sync and better reporting.
"""

import time
import random
import sys
from datetime import datetime, timedelta
from mitra.full_engine import MITRAFull

# ─────────────────────────────────────────────────────────────────────────────
# MASSIVE QUESTION BANK
# ─────────────────────────────────────────────────────────────────────────────
QUESTION_BANK = {
    "elder_medical": [
        "sir mein bahut dard hai", "mujhe raat ko neend nahi aati",
        "meri sugar control nahi ho rahi", "BP kitna hona chahiye",
        "chakkar aata hai uthte waqt", "pet mein jalan",
        "bhukh nahi lagti", "aankhon se dhundhla", "kaano mein awaaz",
        "gala kharab hai", "khujli ho rahi hai", "kamzori lagti hai"
    ],
    "general_medical": [
        "symptoms of typhoid", "how to reduce fever at home",
        "normal blood pressure range", "high cholesterol foods to avoid",
        "how many hours of sleep", "signs of vitamin D deficiency",
        "how to control anxiety", "what is BMI", "paracetamol safety",
        "early signs of diabetes", "high salt effects", "best time to drink water"
    ],
    "farmer_agriculture": [
        "gehu mein konsi khad", "chawal mein keeda ilaj",
        "soil test kahan karaye", "drip irrigation benefits",
        "organic farming start", "PM Kisan yojana", "fasal bima",
        "beej treatment", "maize disease", "tomato leaf wilting",
        "onion fungus", "neem oil spray"
    ],
    "general_wellness": [
        "healthy morning routine", "foods for energy",
        "how to meditate", "intermittent fasting",
        "improve gut health", "warm water benefits",
        "reduce screen time", "best exercise for beginners"
    ]
}

PERSONAS = {
    "elder_medical": {"type": "elder"},
    "general_medical": {"type": "general"},
    "farmer_agriculture": {"type": "farmer"},
    "general_wellness": {"type": "general"},
}

def run_auto_training(duration_minutes: int = 60, model: str = "llama3"):
    end_time = datetime.now() + timedelta(minutes=duration_minutes)
    mitra = MITRAFull(model=model)
    
    if not mitra.ollama.is_running():
        print("[ERROR] Ollama is not running! Run 'ollama serve' first.")
        return

    all_questions = []
    for cat, qs in QUESTION_BANK.items():
        for q in qs:
            all_questions.append((cat, q))

    total_asked = 0
    total_learned = 0
    round_num = 0

    print(f"\n[STARTING] MITRA training with {model} for {duration_minutes}m\n")

    while datetime.now() < end_time:
        round_num += 1
        random.shuffle(all_questions)

        for category, query in all_questions:
            if datetime.now() >= end_time: break

            # Sync from disk
            mitra.knowledge.data = mitra.knowledge._load()
            start_count = mitra.knowledge.get_stats()["total_queries"]

            user_profile = PERSONAS[category]
            remaining = (end_time - datetime.now()).seconds // 60

            # Progress
            print(f"\r[{datetime.now().strftime('%H:%M:%S')}] Round {round_num} | Q: {query[:30]:<30} | Learned: {total_learned} | Left: {remaining}m", end="", flush=True)

            # Ask
            response = mitra.ask(query, f"train_{round_num}", user_profile, verbose=False)
            total_asked += 1

            # Sync and check growth
            mitra.knowledge.data = mitra.knowledge._load()
            if mitra.knowledge.get_stats()["total_queries"] > start_count:
                total_learned += 1
                print(f"\n  [+NEW] Learned: {query[:50]}...")

            time.sleep(1) # slowed down to allow higher quality generation

    print(f"\n\n[COMPLETE] Training finished. Total new responses: {total_learned}")

if __name__ == "__main__":
    mins = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    mod = sys.argv[2] if len(sys.argv) > 2 else "llama3"
    run_auto_training(mins, mod)
