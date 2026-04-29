from speech.listener import listen_command
from speech.speaker import speak
from intent.intent_detector import detect_intent

from handlers.greeting_handler import handle_greeting
from handlers.exit_handler import handle_exit
from handlers.info_handler import handle_info
from handlers.utility_handler import handle_utility

from tasks.system import handle_system
from tasks.ai_chat import ai_reply

from config import JARVIS_NAME
import time


def start_jarvis():
    speak(f"Hello, I am {JARVIS_NAME}. How can I help you?")

    while True:
        command = listen_command()

        # 🔇 Ignore empty input
        if not command or command.strip() == "":
            continue

        command = command.lower().strip()
        print(f"🗣 You said: {command}")

        time.sleep(0.2)

        intent = detect_intent(command)
        print(f"🎯 Detected Intent: {intent}")

        response = None

        # 🚪 EXIT
        if intent == "EXIT":
            response = handle_exit()
            speak(response)
            break

        # 👋 GREETING
        elif intent == "GREETING":
            response = handle_greeting()

        # ⚙️ UTILITY TASKS
        elif intent == "UTILITY":
            response = handle_utility(command)

        # 💻 SYSTEM TASKS
        elif intent == "SYSTEM":
            response = handle_system(command)

        # 📚 INFO (Wikipedia / predefined knowledge)
        elif intent == "INFO":
            response = handle_info(command)

        # 🤖 FALLBACK → AI (MOST IMPORTANT FIX)
        if not response or response.strip() == "":
            print("⚠️ No handler response, switching to AI...")
            response = ai_reply(command)

        # 🧠 Final safety (avoid None / bool crash)
        if not isinstance(response, str):
            response = str(response)

        print(f"🤖 Jarvis: {response}")
        speak(response)


if __name__ == "__main__":
    start_jarvis()