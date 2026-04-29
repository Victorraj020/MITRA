"""
MITRA Full Engine — Self-Training + Ollama Powered
This is the FINAL engine that combines everything:

  Layer 1: WHO Detection
  Layer 2: WHAT Understanding
  Layer 3: HOW Planning
  Layer 4: LEARN & Adapt (persistent memory)
  Layer 5: ROUTE & Deliver
           → Step A: Check KnowledgeStore (learned responses)
           → Step B: If not found, ask Ollama (AI generates new response)
           → Step C: Save new response to KnowledgeStore (self-training)

Every query makes MITRA smarter. Over time, it rarely needs Ollama
because it has learned from past experience.
"""

import requests
import time

from mitra.layers import WhoDetector, WhatUnderstanding, HowPlanner, LearnAdapter
from mitra.knowledge_store import KnowledgeStore


# ─────────────────────────────────────────────
# OLLAMA CONNECTOR (robust version)
# ─────────────────────────────────────────────
class OllamaConnector:
    def __init__(self, model: str = "qwen2.5:0.5b", host: str = "http://127.0.0.1:11434"):
        self.model = model
        self.host = host

    def is_running(self) -> bool:
        try:
            r = requests.get(f"{self.host}/api/tags", timeout=5)
            return r.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, max_retries: int = 2) -> str:
        for attempt in range(max_retries + 1):
            try:
                r = requests.post(
                    f"{self.host}/api/generate",
                    json={
                        "model": self.model, 
                        "prompt": prompt, 
                        "stream": False,
                        "options": {
                            "temperature": 0.8,
                            "num_ctx": 2048,
                            "top_p": 0.9
                        }
                    },
                    timeout=120,
                )
                if r.status_code == 200:
                    return r.json().get("response", "").strip()
                elif r.status_code == 500:
                    if attempt < max_retries:
                        time.sleep(2)
                        continue
                    return f"[Model error. Try: ollama pull phi3:mini then restart.]"
                return f"[Ollama HTTP {r.status_code}]"
            except requests.exceptions.ConnectionError:
                return "[Ollama not running. Run: ollama serve]"
            except requests.exceptions.Timeout:
                return "[Timed out. Ollama is too slow. Try a smaller model.]"
            except Exception as e:
                return f"[Error: {e}]"
        return "[Failed after retries]"


# ─────────────────────────────────────────────
# SMART PROMPT BUILDER
# MITRA shapes the AI prompt based on context
# ─────────────────────────────────────────────
class PromptBuilder:
    STYLE = {
        "very_simple": (
            "You are a caring AI friend for elderly and non-technical users. "
            "Reply in VERY simple, short sentences (3-4 max). "
            "No jargon. Be warm and reassuring like a family member."
        ),
        "simple_actionable": (
            "You are a practical AI advisor for farmers and rural users. "
            "Give step-by-step, actionable advice in plain language. "
            "Mention Indian resources (Krishi Kendra, Kisan Suvidha, ICAR) when helpful. "
            "Keep it to 4-5 sentences."
        ),
        "standard": (
            "You are a knowledgeable and helpful AI assistant. "
            "Give a clear, informative response in 5-7 sentences. "
            "Be accurate and practical."
        ),
    }

    DOMAIN_RULES = {
        "medical": (
            "Safety rules: Never prescribe medicines. "
            "Always say 'consult a doctor' for serious symptoms. "
            "For emergencies, mention calling 108 (India emergency number)."
        ),
        "agriculture": (
            "Context: Indian farming. Reference Indian crops, seasons, and government schemes. "
            "Mention Krishi Kendra or Kisan Suvidha app where relevant."
        ),
        "general": "Be friendly and helpful.",
    }

    def build(self, query: str, intent: str, complexity: str,
              domain: str, is_urgent: bool, past_intents: list) -> str:
        style = self.STYLE.get(complexity, self.STYLE["standard"])
        rules = self.DOMAIN_RULES.get(domain, self.DOMAIN_RULES["general"])

        urgency = (
            "\nURGENCY: This is an emergency. First tell user to stay calm. "
            "Then say call 108 immediately if life-threatening."
        ) if is_urgent else ""

        history = (
            f"\nUser's past questions were about: {', '.join(past_intents[:3])}. "
            "Be consistent with previous advice."
        ) if past_intents else ""

        intent_hint = f"\nDetected need: {intent.replace('_', ' ')}."

        return (
            f"{style}\n\n{rules}{urgency}{history}{intent_hint}\n\n"
            f'User asks: "{query}"\n\n'
            f"Your response (be direct, helpful, concise):"
        )


# ─────────────────────────────────────────────
# MITRA FULL ENGINE
# ─────────────────────────────────────────────
class MITRAFull:
    def __init__(self, model: str = "qwen2.5:0.5b"):
        self.who = WhoDetector()
        self.what = WhatUnderstanding()
        self.how = HowPlanner()
        self.learn = LearnAdapter()
        self.knowledge = KnowledgeStore()
        self.prompt_builder = PromptBuilder()
        self.ollama = OllamaConnector(model=model)
        self._model = model

        # Show startup status
        stats = self.knowledge.get_stats()
        print(f"\n[MITRA] Engine started | Model: {model}")
        print(f"[MITRA] Knowledge base: {stats['total_queries']} learned responses")
        if self.ollama.is_running():
            print(f"[MITRA] Ollama: ONLINE")
        else:
            print(f"[MITRA] Ollama: OFFLINE (run 'ollama serve' in a terminal)")

    def ask(self, query: str, user_id: str = "default",
            user_profile: dict = None, verbose: bool = True) -> str:

        if user_profile is None:
            user_profile = {"type": "general"}

        if verbose:
            print(f"\n{'='*58}")
            print(f"MITRA Processing: '{query}'")
            print(f"{'='*58}")

        # ── Layer 1: WHO ──
        who = self.who.detect(query, user_profile)
        if verbose:
            print(f"[L1-WHO]    type={who['user_type']} | domain={who['domain']} | urgent={who['is_urgent']}")

        # ── Layer 2: WHAT ──
        what = self.what.understand(query, who)
        if verbose:
            print(f"[L2-WHAT]   intent={what['intent']} | entities={what['entities']}")

        # ── Layer 3: HOW ──
        plan = self.how.plan(who, what)
        if verbose:
            print(f"[L3-HOW]    complexity={plan['complexity']}")

        # ── Layer 4: LEARN — get history ──
        past = self.learn.get_frequent_intents(user_id)
        if verbose:
            print(f"[L4-LEARN]  past_intents={past[:3] if past else 'none'}")

        # ── Layer 5: ROUTE & DELIVER ──
        source = "?"
        response = None

        # Step A: Check knowledge store first (self-trained responses)
        cached = self.knowledge.find_best_match(
            intent=what["intent"],
            complexity=plan["complexity"],
            domain=what["domain"],
            query=query,
        )
        if cached:
            response = cached
            source = "KnowledgeStore (learned)"
        else:
            # Step B: Ask Ollama to generate a new response
            source = f"Ollama({self._model})"
            if verbose:
                print(f"[L5-ROUTE]  No cached response. Asking Ollama... (10-30s)")

            prompt = self.prompt_builder.build(
                query=query,
                intent=what["intent"],
                complexity=plan["complexity"],
                domain=what["domain"],
                is_urgent=plan.get("add_emergency_note", False),
                past_intents=past,
            )
            response = self.ollama.generate(prompt)

            # Step C: Save to knowledge store (self-training!)
            if not response.startswith("["):  # only save real responses, not errors
                self.knowledge.learn(
                    query=query,
                    intent=what["intent"],
                    complexity=plan["complexity"],
                    domain=what["domain"],
                    user_type=who["user_type"],
                    response=response,
                    quality_score=5,
                )
                if verbose:
                    print(f"[L5-ROUTE]  Response saved to knowledge base (self-trained!)")

        if verbose:
            print(f"[L5-ROUTE]  Source: {source}")

        # Add emergency note if needed
        if plan.get("add_emergency_note") and "108" not in response:
            response += "\n\n*** EMERGENCY: Call 108 immediately if condition is serious. ***"

        # Save to session memory
        self.learn.remember(user_id, query, what["intent"], response)

        if verbose:
            print(f"\nMITRA Says:\n{response}")
            print(f"{'='*58}\n")

        return response

    def get_knowledge_stats(self):
        stats = self.knowledge.get_stats()
        print(f"\n[MITRA Knowledge Stats]")
        print(f"  Total learned responses : {stats['total_queries']}")
        print(f"  Intents covered         : {len(stats['intents_seen'])}")
        for intent, count in sorted(stats['intents_seen'].items(), key=lambda x: -x[1]):
            print(f"    {intent}: {count} responses")
