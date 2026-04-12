import whisper
import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile
import os
import threading
import subprocess
import asyncio
import edge_tts

# load whisper once at startup
whisper_model = whisper.load_model("base")
_tts_lock = threading.Lock()


def speak(text: str):
    def _speak():
        with _tts_lock:
            async def _run():
                communicate = edge_tts.Communicate(text, voice="en-US-GuyNeural")
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                    tmp_path = f.name
                await communicate.save(tmp_path)

                # get actual mp3 duration
                result = subprocess.run([
                    "powershell", "-c",
                    f"Add-Type -AssemblyName presentationCore;"
                    f"$mp = New-Object System.Windows.Media.MediaPlayer;"
                    f"$mp.Open([uri]'{tmp_path}');"
                    f"Start-Sleep -m 300;"
                    f"$mp.NaturalDuration.TimeSpan.TotalSeconds"
                ], capture_output=True, text=True, shell=False)

                try:
                    duration = float(result.stdout.strip())
                except:
                    duration = max(3, len(text) // 12)

                # now play and wait exact duration + small buffer
                subprocess.run([
                    "powershell", "-c",
                    f"Add-Type -AssemblyName presentationCore;"
                    f"$mp = New-Object System.Windows.Media.MediaPlayer;"
                    f"$mp.Open([uri]'{tmp_path}');"
                    f"$mp.Play();"
                    f"Start-Sleep -m {int((duration + 0.5) * 1000)};"
                    f"$mp.Close()"
                ], shell=False)

                try:
                    os.unlink(tmp_path)
                except:
                    pass

            asyncio.run(_run())
    threading.Thread(target=_speak, daemon=True).start()


def listen_once() -> str | None:
    samplerate = 16000
    duration = 8
    silence_threshold = 0.01
    min_speech_duration = 0.5

    recording = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="float32"
    )
    sd.wait()

    audio = recording.flatten()
    non_silent = np.where(np.abs(audio) > silence_threshold)[0]

    if len(non_silent) == 0:
        return None

    end_sample = min(non_silent[-1] + samplerate, len(audio))
    trimmed = audio[:end_sample]

    if len(trimmed) / samplerate < min_speech_duration:
        return None

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp_path = f.name

    sf.write(tmp_path, trimmed, samplerate)
    result = whisper_model.transcribe(tmp_path, language="en", fp16=False)

    try:
        os.unlink(tmp_path)
    except:
        pass

    text = result["text"].strip()
    return text if text else None