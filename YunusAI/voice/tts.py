import threading
import subprocess
import re

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

_engine = None
_lock = threading.Lock()
_stop_requested = False
_speaking = False


def _engine_get():
    global _engine
    if pyttsx3 is None:
        return None
    if _engine is None:
        try:
            _engine = pyttsx3.init("sapi5")
            _engine.setProperty("rate", 170)
            _engine.setProperty("volume", 1.0)
        except Exception:
            _engine = None
    return _engine


def list_voices():
    engine = _engine_get()
    if engine is None:
        return []
    result = []
    try:
        for v in engine.getProperty("voices") or []:
            result.append((str(v.name), str(v.id)))
    except Exception:
        pass
    return result


def _find_voice(engine):
    voices = engine.getProperty("voices") or []

    # Önce Tolga
    for v in voices:
        name = str(v.name).lower()
        vid = str(v.id).lower()
        if "tolga" in name or "tolga" in vid:
            return v.id

    # Sonra Türkçe ses
    for v in voices:
        text = (str(v.name) + " " + str(v.id)).lower()
        if "tr-tr" in text or "tr_tr" in text or "turk" in text:
            return v.id

    return None


def speak(text):
    global _stop_requested
    text = str(text).strip()
    if not text:
        return False

    stop()
    _stop_requested = False

    # Kod bloklarını ve gereksiz boşlukları temizle
    text = re.sub(r"```.*?```", " kod bloğu ", text, flags=re.S)
    text = re.sub(r"\s+", " ", text).strip()

    threading.Thread(
        target=_worker,
        args=(text,),
        daemon=True
    ).start()
    return True


def _worker(text):
    global _speaking

    with _lock:
        _speaking = True
        try:
            engine = _engine_get()

            if engine is not None:
                voice = _find_voice(engine)
                if voice:
                    engine.setProperty("voice", voice)

                engine.setProperty("rate", 170)
                engine.setProperty("volume", 1.0)

                if not _stop_requested:
                    engine.say(text)
                    engine.runAndWait()
                return

            # pyttsx3 yoksa Windows SAPI'yi doğrudan dene
            safe = text.replace("'", "''")
            ps = (
                "Add-Type -AssemblyName System.Speech; "
                "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$v=$s.GetInstalledVoices() | "
                "Where-Object {$_.VoiceInfo.Name -like '*Tolga*' "
                "-or $_.VoiceInfo.Culture.Name -eq 'tr-TR'} | "
                "Select-Object -First 1; "
                "if($v){$s.SelectVoice($v.VoiceInfo.Name)}; "
                f"$s.Speak('{safe}'); $s.Dispose();"
            )
            if not _stop_requested:
                subprocess.run(
                    ["powershell", "-NoProfile", "-Command", ps],
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    check=False
                )
        except Exception as e:
            print("TTS hatası:", e)
        finally:
            _speaking = False


def stop():
    global _stop_requested, _speaking
    _stop_requested = True
    if _engine is not None:
        try:
            _engine.stop()
        except Exception:
            pass
    _speaking = False


def is_speaking():
    return _speaking


def test_voice():
    return speak("Merhaba. Ben Yunus AI. Türkçe ses sistemim çalışıyor.")
