"""
MITRA Self-Training Knowledge Store
A persistent JSON knowledge base that grows every time MITRA answers a query.
MITRA checks here FIRST before asking Ollama — this is how it "trains itself".
"""

import json
import os
from datetime import datetime


KNOWLEDGE_FILE = os.path.join(os.path.dirname(__file__), "..", "mitra_knowledge.json")


class KnowledgeStore:
    def __init__(self):
        self.path = os.path.abspath(KNOWLEDGE_FILE)
        self.data = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"entries": [], "stats": {"total_queries": 0, "intents_seen": {}}}

    def _save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def find_best_match(self, intent: str, complexity: str, domain: str, query: str = "") -> str:
        """
        Look for learned responses for this intent+complexity.
        Uses keyword overlap to find the most relevant cached response.
        """
        candidates = [
            e for e in self.data["entries"]
            if e["intent"] == intent
            and e["complexity"] == complexity
            and e.get("quality_score", 0) >= 3
        ]
        if not candidates:
            return None

        if not query or len(candidates) == 1:
            return max(candidates, key=lambda e: e.get("quality_score", 0))["response"]

        # Score each candidate by keyword overlap with the new query
        query_words = set(query.lower().split())
        def overlap_score(entry):
            entry_words = set(entry["query"].lower().split())
            return len(query_words & entry_words) + entry.get("quality_score", 3)

        best = max(candidates, key=overlap_score)
        return best["response"]

    def learn(self, query: str, intent: str, complexity: str, domain: str,
              response: str, user_type: str, quality_score: int = 5):
        """
        Save a new learned response. Allows multiple responses per intent
        so MITRA can pick the best match for different phrasings.
        Max 5 responses per intent+complexity to keep the file small.
        """
        # Count existing entries for this intent+complexity
        existing = [
            e for e in self.data["entries"]
            if e["intent"] == intent and e["complexity"] == complexity
        ]
        if len(existing) >= 15:  # cap at 15 per slot
            return

        # Don't save exact duplicate responses
        if any(e["response"] == response for e in existing):
            return

        entry = {
            "id": len(self.data["entries"]) + 1,
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "intent": intent,
            "complexity": complexity,
            "domain": domain,
            "user_type": user_type,
            "response": response,
            "quality_score": quality_score,
        }
        self.data["entries"].append(entry)

        # Update stats
        self.data["stats"]["total_queries"] += 1
        self.data["stats"]["intents_seen"][intent] = \
            self.data["stats"]["intents_seen"].get(intent, 0) + 1

        self._save()

    def update_score(self, entry_id: int, new_score: int):
        """Update the quality score of a past response (for feedback loops)."""
        for entry in self.data["entries"]:
            if entry["id"] == entry_id:
                entry["quality_score"] = new_score
                self._save()
                return True
        return False

    def get_stats(self) -> dict:
        return self.data["stats"]

    def get_all_entries(self) -> list:
        return self.data["entries"]
