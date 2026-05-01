import pyttsx3
import time
import threading

_lock = threading.Lock()

def _do_speak(text):
    with _lock:
        engine = pyttsx3.init("sapi5")
        voices = engine.getProperty("voices")
        engine.setProperty("voice", voices[0].id)
        engine.setProperty("rate", 165)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        time.sleep(0.2)

def speak(text):
    print("🤖 Jarvis:", text)
    t = threading.Thread(target=_do_speak, args=(text,), daemon=True)
    t.start()