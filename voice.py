import subprocess
import threading

try:
    import pyttsx3
except Exception:  # pragma: no cover - handled gracefully when dependency is missing
    pyttsx3 = None


class VoiceManager:
    """Speak workout announcements using the best available Windows voice engine."""

    def __init__(self, enabled=True):
        self.enabled = enabled
        self.engine = None
        self.sapi_voice = None
        self._initialize()

    def _initialize(self):
        if pyttsx3 is not None:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 180)
                self.engine.setProperty("volume", 1.0)
                return
            except Exception:
                self.engine = None

        try:
            import win32com.client as wincl

            self.sapi_voice = wincl.Dispatch("SAPI.SpVoice")
            self.sapi_voice.Volume = 100
            self.sapi_voice.Rate = 0
        except Exception:
            self.sapi_voice = None

    def set_enabled(self, enabled):
        self.enabled = enabled

    def speak(self, text):
        if not self.enabled or not text:
            return

        thread = threading.Thread(target=self._speak_sync, args=(text,), daemon=True)
        thread.start()

    def _speak_sync(self, text):
        if self.sapi_voice is not None:
            try:
                self.sapi_voice.Speak(text)
                return
            except Exception:
                pass

        if self.engine is not None:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
                return
            except Exception:
                pass

        try:
            safe_text = text.replace("'", "''")
            command = (
                "$null = Add-Type -AssemblyName System.Speech; "
                f"$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"$speaker.Speak('{safe_text}')"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", command],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
        except Exception:
            print(text)

    def shutdown(self):
        if self.engine is not None:
            try:
                self.engine.stop()
            except Exception:
                pass
