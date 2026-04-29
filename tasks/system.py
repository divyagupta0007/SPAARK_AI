import os

def handle_system(command):
    if "open chrome" in command:
        os.system("start chrome")
        return "Opening Chrome"

    if "open notepad" in command:
        os.system("notepad")
        return "Opening Notepad"

    if "open vscode" in command or "open vs code" in command:
        os.system("code")
        return "Opening Visual Studio Code"

    return None