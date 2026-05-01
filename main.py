import sys

from speech.listener import listen_command
from speech.speaker import speak
from intent.intent_detector import detect_intent
from dotenv import load_dotenv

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

    last_command = ""
    last_time = 0

    while True:
        command = listen_command()

        # 🔇 Ignore empty input
        if not command or command.strip() == "":
            continue

        command = command.lower().strip()

        # 🧠 BLOCK DUPLICATE (same command within 2 seconds)
        current_time = time.time()
        if command == last_command and (current_time - last_time) < 2:
            continue

        last_command = command
        last_time = current_time

        # 🧠 Handle wake word only
        if command in ["jarvis", "hey"]:
            speak("Yes?")
            continue

        intent = detect_intent(command)
        print(f"🎯 Detected Intent: {intent}")

        response = None

        # ================= 🚪 EXIT =================
        if intent == "EXIT" or any(word in command for word in ["exit", "quit", "stop"]):
            response = handle_exit()
            speak(response)
            return   # 🔥 VERY IMPORTANT (prevents duplicate loop)

        # ================= 👋 GREETING =================
        elif intent == "GREETING" and len(command.split()) <= 3:
            response = handle_greeting()

        # ================= ⚙️ UTILITY =================
        elif intent == "UTILITY":
            response = handle_utility(command)

        # SYSTEM =================
        elif intent == "SYSTEM":
            response = handle_system(command)
# INFO 
        elif intent == "INFO":
            response = handle_info(command)

            # 🔥 IMPORTANT: allow AI if weak/default response
            if response and "still learning" in response.lower():
                response = None

        # AI FALLBACK 
        if not response or str(response).strip() == "":
            print("⚠️ Switching to AI...")
            response = ai_reply(command)

        # 🧠 Final safety
        if not isinstance(response, str):
            response = str(response)

        speak(response)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].lower() == "gui":
        from gui import launch_gui
        launch_gui()
    else:
        print("Run with 'py main.py gui' for GUI mode, or just 'py main.py' for CLI.")
        start_jarvis()
