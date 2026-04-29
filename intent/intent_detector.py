from intent.intent_map import INTENTS

def detect_intent(command: str):
    command = command.lower()

    for intent, keywords in INTENTS.items():
        for word in keywords:
            if word in command:
                return intent

    return "UNKNOWN"