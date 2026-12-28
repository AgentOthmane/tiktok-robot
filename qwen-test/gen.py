import time, subprocess, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

TEXT = ("Tu vis à Pompéi, le jour où le Vésuve va exploser. Il te reste moins de vingt-quatre heures. "
        "Nous sommes en l'an soixante-dix-neuf, près de la baie de Naples.")
VOICES = {
    "pose 1": "A French man aged 25 to 30, native French from France. Normal everyday speaking voice, medium pitch, relaxed and clear. No dramatic effect. Calm, even, matter-of-fact tone. Never sounds surprised or amazed.",
    "pose 2": "A French man aged 25 to 30, native French from France. Normal everyday speaking voice, medium pitch, relaxed and clear. No dramatic effect. Steady and composed, flat falling intonation at the end of sentences. Not surprised, not excited.",
}
torch.manual_seed(1)
t = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
log = [f"chargement {time.time()-t:.0f} s"]
for name, desc in VOICES.items():
    torch.manual_seed(1)
    t = time.time()
    wavs, sr = model.generate_voice_design(text=TEXT, language="French", instruct=desc)
    sf.write(f"{name}.wav", wavs[0], sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{name}.wav", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "160k", f"qwen-test/qwen {name}.mp3"], check=True)
    log.append(f"{name}: {len(wavs[0])/sr:.1f} s d'audio en {time.time()-t:.0f} s")
    print(log[-1], flush=True)
    open("qwen-test/resultat.txt", "w").write("\n".join(log) + "\n")
