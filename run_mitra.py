"""
MITRA Interactive Runner — Self-Trained + Safety Filtered
Run: python run_mitra.py
"""

from mitra.full_engine import MITRAFull

# ─────────────────────────────────────────────
# SAFETY FILTER — block inappropriate queries
# ─────────────────────────────────────────────
BLOCKED_TOPICS = [
    "sex", "porn", "nude", "naked", "adult", "xxx", "rape",
    "kill", "murder", "suicide", "bomb", "drug", "cocaine",
    "hack", "steal", "chori", "hatya", "aatankwad",
]

SAFE_RESPONSE = (
    "MITRA is a health and farming assistant. "
    "I can only help with medical symptoms, agriculture advice, "
    "and general wellness. Please ask something related to those topics."
)

def is_safe(query: str) -> bool:
    q = query.lower()
    return not any(word in q for word in BLOCKED_TOPICS)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
mitra = MITRAFull(model="qwen2.5:0.5b")

print("\n" + "=" * 58)
print("  MITRA - Self-Trained AI Assistant")
print("  Created by Victorraj")
print("=" * 58)
print("\nUser Types:  1=elder  2=farmer  3=general")
print("Commands:    'stats'  'quit'")
print("-" * 58)

USER_TYPE_MAP = {"1": "elder", "2": "farmer", "3": "general"}

while True:
    try:
        print("-" * 58)
        query = input("Your query: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\n\nGoodbye! MITRA always here to help.")
        break

    if not query:
        continue

    if query.lower() in ["quit", "exit", "q"]:
        print("\nGoodbye! MITRA always here to help.")
        break

    if query.lower() == "stats":
        mitra.get_knowledge_stats()
        continue

    # Safety check
    if not is_safe(query):
        print(f"\nMITRA Says:\n{SAFE_RESPONSE}\n")
        continue

    choice = input("User type (1=elder / 2=farmer / 3=general) [default=3]: ").strip()
    user_type = USER_TYPE_MAP.get(choice, "general")

    mitra.ask(
        query=query,
        user_id=f"user_{user_type}",
        user_profile={"type": user_type},
        verbose=True,
    )
