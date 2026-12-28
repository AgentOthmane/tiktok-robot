import time, subprocess, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

TEXT = ("Et si ton pays disparaissait sous la mer ? C'est la question que se posent les habitants de Tuvalu. "
        "Neuf petites îles perdues au milieu du Pacifique, à deux mètres au-dessus de l'eau.")
VOICES = {
    "normal 1": "A French man aged 25 to 30, native French from France. Normal everyday speaking voice, medium pitch, relaxed and clear. No dramatic effect.",
    "normal 2": "A young French man around 27, native French accent. He talks naturally, like explaining something to a friend. Medium pitch, natural pace.",
    "normal 3": "A French man in his late twenties, Parisian native accent. Ordinary neutral voice, slightly lively, very natural, not an announcer.",
}
torch.manual_seed(1)
t = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
log = [f"chargement {time.time()-t:.0f} s"]
for name, desc in VOICES.items():
    t = time.time()
    wavs, sr = model.generate_voice_design(text=TEXT, language="French", instruct=desc)
    sf.write(f"{name}.wav", wavs[0], sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{name}.wav", "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "160k", f"qwen-test/qwen {name}.mp3"], check=True)
    log.append(f"{name}: {len(wavs[0])/sr:.1f} s d'audio en {time.time()-t:.0f} s")
    print(log[-1], flush=True)
    open("qwen-test/resultat.txt", "w").write("\n".join(log) + "\n")
