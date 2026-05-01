import tkinter as tk
from tkinter import ttk
import threading
import time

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


class JarvisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JARVIS AI")
        self.root.geometry("720x620")
        self.root.configure(bg="#0a0a0f")
        self.root.resizable(False, False)

        self.bg = "#0a0a0f"
        self.card = "#12121a"
        self.cyan = "#00f0ff"
        self.green = "#00ff88"
        self.red = "#ff3366"
        self.text = "#e0e0e0"
        self.dim = "#8899aa"

        self.running = True
        self.listening = False
        self.auto_listen = False
        self.listen_thread = None
        self._build_ui()
        self._insert_welcome()

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.root, bg=self.bg, height=55)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text="◉ JARVIS", font=("Segoe UI", 17, "bold"), bg=self.bg, fg=self.cyan).pack(side=tk.LEFT, padx=18, pady=10)
        self.status_dot = tk.Label(hdr, text="●", font=("Segoe UI", 12), bg=self.bg, fg="#334455")
        self.status_dot.pack(side=tk.RIGHT, padx=5, pady=10)
        self.status_text = tk.Label(hdr, text="Idle", font=("Segoe UI", 10), bg=self.bg, fg=self.dim)
        self.status_text.pack(side=tk.RIGHT, pady=10)

        # Chat area
        chat_frame = tk.Frame(self.root, bg=self.card)
        chat_frame.pack(padx=15, pady=5, fill=tk.BOTH, expand=True)
        self.chat_box = tk.Text(chat_frame, wrap=tk.WORD, font=("Segoe UI", 12),
                                bg=self.card, fg=self.text, padx=12, pady=12, bd=0,
                                highlightthickness=0, state=tk.DISABLED, spacing1=4, spacing3=4)
        self.chat_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb = ttk.Scrollbar(chat_frame, command=self.chat_box.yview)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_box.config(yscrollcommand=sb.set)
        self.chat_box.tag_config("u", foreground=self.cyan, font=("Segoe UI", 12, "bold"))
        self.chat_box.tag_config("j", foreground=self.green, font=("Segoe UI", 12, "bold"))
        self.chat_box.tag_config("m", foreground=self.text)
        self.chat_box.tag_config("t", foreground="#445566", font=("Segoe UI", 9))
        self.chat_box.tag_config("s", foreground=self.dim, font=("Segoe UI", 10, "italic"))

        # Input
        inp = tk.Frame(self.root, bg=self.bg)
        inp.pack(padx=15, pady=(5, 10), fill=tk.X)
        self.entry = tk.Entry(inp, font=("Segoe UI", 13), bg=self.card, fg=self.text,
                              insertbackground=self.cyan, bd=0, highlightthickness=1,
                              highlightcolor=self.cyan, highlightbackground="#1a1a2e")
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.handle_text())
        self.mic_btn = tk.Button(inp, text="🎤", font=("Segoe UI", 14), bg=self.card, fg=self.cyan,
                                 activebackground="#1a1a2e", bd=0, cursor="hand2", width=4,
                                 command=self.toggle_listen)
        self.mic_btn.pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(inp, text="Send", font=("Segoe UI", 12, "bold"), bg=self.cyan, fg=self.bg,
                  activebackground="#00d0dd", bd=0, cursor="hand2", width=8,
                  command=self.handle_text).pack(side=tk.LEFT)

        # Footer
        foot = tk.Frame(self.root, bg=self.bg)
        foot.pack(padx=15, pady=(0, 15), fill=tk.X)
        self.auto_btn = tk.Button(foot, text="Auto-Listen: OFF", font=("Segoe UI", 10),
                                  bg=self.card, fg=self.dim, activebackground="#1a1a2e", bd=0,
                                  cursor="hand2", command=self.toggle_auto)
        self.auto_btn.pack(side=tk.LEFT)
        tk.Button(foot, text="Exit", font=("Segoe UI", 10), bg=self.card, fg=self.red,
                  activebackground="#1a1a2e", bd=0, cursor="hand2", command=self.stop_app).pack(side=tk.RIGHT)

    def _ts(self):
        return time.strftime("%H:%M")

    def _insert_welcome(self):
        self._system("JARVIS initialized. Ready.")
        self.add_chat("Jarvis", f"Hello, I am {JARVIS_NAME}. How can I help you?")

    def _system(self, txt):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.insert(tk.END, f"  {txt}\n", "s")
        self.chat_box.config(state=tk.DISABLED)
        self.chat_box.see(tk.END)

    def add_chat(self, sender, msg):
        self.chat_box.config(state=tk.NORMAL)
        ts = self._ts()
        if sender.lower() == "you":
            self.chat_box.insert(tk.END, f"{ts} ", "t")
            self.chat_box.insert(tk.END, "You  ", "u")
            self.chat_box.insert(tk.END, f"{msg}\n", "m")
        else:
            self.chat_box.insert(tk.END, f"{ts} ", "t")
            self.chat_box.insert(tk.END, "JARVIS  ", "j")
            self.chat_box.insert(tk.END, f"{msg}\n", "m")
        self.chat_box.config(state=tk.DISABLED)
        self.chat_box.see(tk.END)

    def handle_text(self):
        cmd = self.entry.get().strip()
        self.entry.delete(0, tk.END)
        if cmd:
            self.process_command(cmd.lower())

    def set_status(self, text, color):
        self.status_text.config(text=text)
        self.status_dot.config(fg=color)

    def toggle_listen(self):
        if self.listening:
            self.listening = False
            self.set_status("Idle", "#334455")
            self.mic_btn.config(fg=self.cyan)
            return
        self.listening = True
        self.set_status("Listening...", self.red)
        self.mic_btn.config(fg=self.red)
        self.listen_thread = threading.Thread(target=self.listen_loop, daemon=True)
        self.listen_thread.start()

    def toggle_auto(self):
        self.auto_listen = not self.auto_listen
        if self.auto_listen:
            self.auto_btn.config(text="Auto-Listen: ON", fg=self.green)
            if not self.listening:
                self.toggle_listen()
        else:
            self.auto_btn.config(text="Auto-Listen: OFF", fg=self.dim)
            if self.listening:
                self.toggle_listen()

    def listen_loop(self):
        while self.listening and self.running:
            try:
                self.root.after(0, lambda: self.set_status("Listening...", self.red))
                cmd = listen_command()
                if cmd:
                    self.root.after(0, lambda c=cmd: self.process_command(c))
                    if not self.auto_listen:
                        self.listening = False
                        self.root.after(0, lambda: self.set_status("Idle", "#334455"))
                        self.root.after(0, lambda: self.mic_btn.config(fg=self.cyan))
                        break
            except Exception as e:
                self.root.after(0, lambda e=str(e): self._system(f"Listen error: {e}"))
                break

    def process_command(self, command):
        self.add_chat("You", command)
        intent = detect_intent(command)
        response = None
        if intent == "EXIT" or any(w in command for w in ["exit", "stop", "quit"]):
            response = handle_exit()
            self.add_chat("Jarvis", response)
            speak(response)
            self.stop_app()
            return
        elif intent == "GREETING":
            response = handle_greeting()
        elif intent == "UTILITY":
            response = handle_utility(command)
        elif intent == "SYSTEM":
            response = handle_system(command)
        elif intent == "INFO":
            response = handle_info(command)
            if response and "still learning" in response.lower():
                response = None
        if not response:
            self._system("Thinking...")
            response = ai_reply(command)
        self.add_chat("Jarvis", response)
        speak(response)

    def stop_app(self):
        self.running = False
        self.listening = False
        self.root.destroy()


def launch_gui():
    root = tk.Tk()
    JarvisGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
