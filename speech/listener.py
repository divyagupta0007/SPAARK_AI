import speech_recognition as sr

def listen_command():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("🎧 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(
            source,
            timeout=5,
            phrase_time_limit=7
        )

    try:
        command = recognizer.recognize_google(audio, language="en-IN")
        print("🗣 You said:", command)
        return command.lower()

    except sr.WaitTimeoutError:
        print("⏱ Listening timeout")
        return ""

    except sr.UnknownValueError:
        print("❓ Could not understand")
        return ""

    except sr.RequestError as e:
        print("⚠ API error:", e)
        return ""