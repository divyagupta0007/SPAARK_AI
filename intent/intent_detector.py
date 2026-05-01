import re
from intent.intent_map import INTENTS   # ✅ FIX 1: import INTENTS


def clean_words(text: str):
    """Convert sentence into clean word list"""
    return re.findall(r"\b\w+\b", text.lower())


def rule_based_intent(command: str):
    words = clean_words(command)

    # ✅ Priority 1: multi-word phrases
    for intent, keywords in INTENTS.items():
        for key in keywords:
            key = key.lower().strip()
            if " " in key and key in command:
                return intent

    # ✅ Priority 2: exact word match
    for intent, keywords in INTENTS.items():
        for key in keywords:
            key = key.lower().strip()
            if " " not in key and key in words:
                return intent

    return None


def detect_intent(command: str) -> str:
    if not command:
        return "UNKNOWN"

    command = command.lower().strip()

    intent = rule_based_intent(command)
    if intent:
        return intent

    return "UNKNOWN"