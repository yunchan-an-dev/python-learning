import time
import tkinter as tk
from tkinter import messagebox
import random
from pynput import mouse
import threading


class FocusGuard:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("FocusGuard - Produktivitäts-Assistant")
        self.window.geometry("400x300")
        self.window.configure(bg="#2b2b2b")
        
        # Farben
        self.bg_color = "#2b2b2b"
        self.text_color = "#ffffff"
        self.button_color = "#0078d4"
        
        # Variablen
        self.inactive_time = 0
        self.is_running = False
        self.last_mouse_position = mouse.Controller().position
        self.math_questions = [
            ("Was ist 7 × 8?", 56),
            ("Was ist 15 + 23?", 38),
            ("Was ist 100 - 47?", 53),
            ("Was ist 9 × 12?", 108),
            ("Was ist 50 + 75?", 125),
        ]
        
        # UI erstellen
        self.create_ui()
        
    def create_ui(self):
        # Titel
        title = tk.Label(
            self.window,
            text="FocusGuard",
            font=("Arial", 24, "bold"),
            bg=self.bg_color,
            fg="#00d4ff"
        )
        title.pack(pady=10)
        
        # Info-Text
        info = tk.Label(
            self.window,
            text="Dein persönlicher Produktivitäts-Wächter\nÜberwacht deine Browser-Aktivität",
            font=("Arial", 10),
            bg=self.bg_color,
            fg=self.text_color
        )
        info.pack(pady=10)
        
        # Status-Label
        self.status_label = tk.Label(
            self.window,
            text="⏱️ Inaktiv: 0 Sekunden",
            font=("Arial", 14, "bold"),
            bg=self.bg_color,
            fg="#00ff00"
        )
        self.status_label.pack(pady=20)
        
        # Button-Frame
        button_frame = tk.Frame(self.window, bg=self.bg_color)
        button_frame.pack(pady=20)
        
        # Start-Button
        self.start_button = tk.Button(
            button_frame,
            text="▶️ START",
            command=self.start_monitoring,
            bg=self.button_color,
            fg=self.text_color,
            font=("Arial", 12, "bold"),
            width=15,
            cursor="hand2"
        )
        self.start_button.pack(side="left", padx=10)
        
        # Stop-Button
        self.stop_button = tk.Button(
            button_frame,
            text="⏹️ STOP",
            command=self.stop_monitoring,
            bg="#d41a1a",
            fg=self.text_color,
            font=("Arial", 12, "bold"),
            width=15,
            cursor="hand2",
            state="disabled"
        )
        self.stop_button.pack(side="left", padx=10)
        
        # Einstellungen-Text
        settings = tk.Label(
            self.window,
            text="⚙️ Nach 5 min: Frage\nNach 10 min: Mathe-Aufgabe\nNach 15 min: Warnung",
            font=("Arial", 9),
            bg=self.bg_color,
            fg="#cccccc"
        )
        settings.pack(pady=10)
        
    def start_monitoring(self):
        self.is_running = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_label.config(text="🟢 Überwachung AKTIV!")
        
        # Monitoring in separatem Thread starten
        thread = threading.Thread(target=self.monitor_loop, daemon=True)
        thread.start()
        
    def stop_monitoring(self):
        self.is_running = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.status_label.config(text="⏸️ Überwachung PAUSED")
        self.inactive_time = 0
        
    def monitor_loop(self):
        while self.is_running:
            current_position = mouse.Controller().position
            
            # Wenn Maus bewegt wird → zurücksetzen
            if current_position != self.last_mouse_position:
                self.inactive_time = 0
                self.last_mouse_position = current_position
            else:
                self.inactive_time += 1
                
                # UI aktualisieren
                self.window.after(0, self.update_status)
                
                # Nach 5 Minuten (300 Sekunden) - Frage
                if self.inactive_time == 300:
                    self.window.after(0, self.show_question)
                
                # Nach 10 Minuten (600 Sekunden) - Mathe-Aufgabe
                if self.inactive_time == 600:
                    self.window.after(0, self.show_math_challenge)
                
                # Nach 15 Minuten (900 Sekunden) - Warnung
                if self.inactive_time == 900:
                    self.window.after(0, self.show_warning)
            
            time.sleep(1)  # Jede Sekunde prüfen
            
    def update_status(self):
        minutes = self.inactive_time // 60
        seconds = self.inactive_time % 60
        self.status_label.config(
            text=f"⏱️ Inaktiv: {minutes}:{seconds:02d}"
        )
        
    def show_question(self):
        response = messagebox.askyesno(
            "FocusGuard - Fokus-Check",
            "👀 Hey! Bist du noch konzentriert?\n\nOder bist du in YouTube/Social Media abgelenkt?"
        )
        if not response:
            messagebox.showwarning(
                "FocusGuard",
                "⚠️ Zurück zur Aufgabe!\n\nDu brauchst einen Pause-Plan! ☕"
            )
            
    def show_math_challenge(self):
        question, answer = random.choice(self.math_questions)
        
        # Fenster für Input
        dialog = tk.Toplevel(self.window)
        dialog.title("FocusGuard - Mathe-Challenge!")
        dialog.geometry("400x150")
        dialog.configure(bg="#2b2b2b")
        dialog.attributes('-topmost', True)  # Immer oben anzeigen
        
        label = tk.Label(
            dialog,
            text=f"🧮 Mathe-Aufgabe:\n\n{question}",
            font=("Arial", 14, "bold"),
            bg="#2b2b2b",
            fg="#00ff00"
        )
        label.pack(pady=20)
        
        entry = tk.Entry(dialog, font=("Arial", 12), width=20)
        entry.pack(pady=10)
        entry.focus()
        
        def check_answer():
            try:
                user_answer = int(entry.get())
                if user_answer == answer:
                    messagebox.showinfo(
                        "FocusGuard",
                        f"✅ Richtig!\n\nAntwort: {answer}\n\nGut gemacht! Weiter so! 💪"
                    )
                else:
                    messagebox.showerror(
                        "FocusGuard",
                        f"❌ Falsch!\n\nRichtig wäre: {answer}\n\nNochmal probieren!"
                    )
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Fehler", "Bitte eine Zahl eingeben!")
        
        button = tk.Button(
            dialog,
            text="Antwort prüfen",
            command=check_answer,
            bg="#0078d4",
            fg="white",
            font=("Arial", 11, "bold")
        )
        button.pack(pady=10)
        
    def show_warning(self):
        messagebox.showerror(
            "FocusGuard - WARNUNG",
            "⏰ 15 MINUTEN INAKTIVITÄT!\n\n"
            "Du bist zu lange in YouTube/Browser!\n\n"
            "🚨 Zeit für eine echte Pause oder\n"
            "zurück zur Aufgabe! ⬅️"
        )

# App starten
if __name__ == "__main__":
    app = FocusGuard()
    app.window.mainloop()
