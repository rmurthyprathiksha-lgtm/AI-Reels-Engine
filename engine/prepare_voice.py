"""Turn whatever recording is in ../voice into a clean reference for voice copying.   python prepare_voice.py [file]"""
import glob, os, subprocess, sys
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = os.environ.get("VOICE_DIR", f"{ROOT}/voice")
src = sys.argv[1] if len(sys.argv) > 1 else max((f for e in ("wav", "m4a", "mp3", "mp4", "mov", "ogg", "opus", "aac", "flac") for f in glob.glob(f"{V}/*.{e}")), key=os.path.getmtime, default=None)
if not src: sys.exit("NO RECORDING: put a file in the voice folder first")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "24000", "-af", "highpass=f=70,afftdn=nr=8,loudnorm=I=-20:TP=-2", "-ar", "24000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
w = np.frombuffer(raw, "<f4").copy(); sr = 24000; h = sr // 50
rms = np.sqrt(np.mean(w[: len(w) // h * h].reshape(-1, h) ** 2, 1)); floor, speech = np.percentile(rms, 10), np.percentile(rms, 80); talk = rms > max(floor * 3, speech * .12)
if talk.sum() / 50 < 8: sys.exit(f"CANNOT USE THIS RECORDING: only {talk.sum() / 50:.0f} s of clear speech found, need at least 10. Either it is too short or the room is too noisy")
L = min(len(rms), 15 * 50); score = np.convolve(talk, np.ones(L), "valid"); a = int(score.argmax()) * h  # best 15 seconds
clip = w[a:a + L * h]; os.makedirs(f"{V}/prepared", exist_ok=True); sf.write(f"{V}/prepared/reference.wav", clip, sr)
snr = 20 * np.log10(speech / max(floor, 1e-6)); print(f"reference ready from {os.path.basename(src)}: {len(clip) / sr:.0f} s, speech to noise {snr:.0f} dB", "(noisy, a quieter room would copy better)" if snr < 22 else "")
