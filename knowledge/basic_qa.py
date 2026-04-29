# knowledge/basic_qa.py

qa_data = {
    # OS
    "what is os": "An Operating System is system software that manages hardware and software resources.",
    "what is operating system": "An Operating System manages computer hardware and software.",

    # Database
    "what is database": "A database is an organized collection of data that can be easily accessed, managed, and updated.",
    "define database": "A database stores structured information electronically.",

    # AI
    "what is ai": "Artificial Intelligence is the simulation of human intelligence in machines.",
    "define ai": "AI enables machines to think, learn, and make decisions.",

    # AIM
    "aim": "Aim refers to a goal or purpose.",
    "what is aim": "Aim means the objective or purpose you want to achieve."
}

# aliases / normalization map
ALIASES = {
    "a i": "ai",
    "artificial intelligence": "ai",
    "db": "database",
    "operating system": "os"
}


def normalize(text: str) -> str:
    text = text.lower().strip()

    fillers = ["please", "tell me", "can you", "explain", "define"]
    for f in fillers:
        text = text.replace(f, "").strip()

    for k, v in ALIASES.items():
        text = text.replace(k, v)

    return text


def get_qa_answer(command: str):
    command = normalize(command)

    # exact match
    if command in qa_data:
        return qa_data[command]

    # partial match
    for question, answer in qa_data.items():
        if question in command or command in question:
            return answer

    return None