import time, subprocess, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

TEXT = ("Et si ton pays disparaissait sous la mer ? C'est la question que se posent les habitants de Tuvalu. "
        "Neuf petites îles perdues au milieu du Pacifique, à deux mètres au-dessus de l'eau.")
VOICES = {
    "grave": "A French man in his thirties, native French accent. Deep, dark voice. Calm but dynamic documentary narrator, captivating, with short pauses.",
    "intense": "A French male storyteller, native French accent. Low, warm and intense voice, building suspense, energetic pace, very natural and expressive.",
    "femme": "A French woman, native French accent. Low, serious voice, documentary narrator, calm but engaging and natural.",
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
