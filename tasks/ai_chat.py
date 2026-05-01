from groq import Groq
import os
from dotenv import load_dotenv

# 🔐 Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

# 🧠 Debug (you can remove later)
if not API_KEY:
    print("❌ GROQ_API_KEY not found. Check your .env file")

# 🔌 Initialize client safely
client = Groq(api_key=API_KEY)

SYSTEM_PROMPT = "You are Jarvis, a smart AI assistant. Give short, clear, and helpful answers."


def ai_reply(message):
    try:
        chat = client.chat.completions.create(
            model="llama-3.3-70b-versatile",   # ✅ working model
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message}
            ],
            temperature=0.5,
            max_tokens=120
        )

        # ✅ Safe extraction
        if chat and chat.choices:
            reply = chat.choices[0].message.content.strip()
            return reply

        return None  

    except Exception as e:
        print("❌ GROQ API ERROR:", e)
        return None   