# 1) dessine deux voix plus aiguës (25 ans) ; 2) les copie avec le modèle Base sur de nouvelles phrases,
# pour juger la voix telle qu'elle sonnera dans le robot.
import gc, time, subprocess, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

REF_TEXT = ("Tu vis à Pompéi, le jour où le Vésuve va exploser. Il te reste moins de vingt-quatre heures. "
            "Nous sommes en l'an soixante-dix-neuf, près de la baie de Naples.")
PHRASES = [
    "Ce matin, tu entres chez le boulanger. Le pain sort du four, la rue est pleine, personne ne s'inquiète.",
    "Vers treize heures, la montagne explose. Une colonne de cendres monte à plus de trente kilomètres.",
]
BASE = ("A 25 year old French man, native French from France. Light, higher-pitched young male voice, tenor range. "
        "Normal everyday speaking voice, relaxed and clear. No dramatic effect. ")
VOICES = {
    "aigue 1": BASE + "Calm, even, matter-of-fact tone. Never sounds surprised or amazed.",
    "aigue 2": BASE + "Friendly and natural, steady pace, flat falling intonation at the end of sentences. Not surprised, not excited.",
}
log = []
def note(line):
    log.append(line); print(line, flush=True)
    open("qwen-test/resultat.txt", "w").write("\n".join(log) + "\n")

def mp3(inputs, out):
    args = sum((["-i", p] for p in inputs), [])
    graph = "".join(f"[{i}:a]apad=pad_dur=0.35[a{i}];" for i in range(len(inputs)))
    graph += "".join(f"[a{i}]" for i in range(len(inputs))) + f"concat=n={len(inputs)}:v=0:a=1,loudnorm=I=-16:TP=-1.5"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", graph,
                    "-ar", "44100", "-b:a", "160k", out], check=True)

def load(kind):
    return Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}", device_map="cpu", dtype=torch.float32)

model = load("VoiceDesign")
for name, desc in VOICES.items():
    torch.manual_seed(1)
    wavs, sr = model.generate_voice_design(text=REF_TEXT, language="French", instruct=desc)
    sf.write(f"ref {name}.wav", wavs[0], sr)
    mp3([f"ref {name}.wav"], f"qwen-test/qwen {name}.mp3")
    note(f"{name}: dessinée")
del model; gc.collect()

model = load("Base")
for name in VOICES:
    prompt = model.create_voice_clone_prompt(ref_audio=f"ref {name}.wav", ref_text=REF_TEXT)
    parts, t = [], time.time()
    for i, phrase in enumerate(PHRASES):
        torch.manual_seed(1)
        wavs, sr = model.generate_voice_clone(text=phrase, language="French", voice_clone_prompt=prompt)
        sf.write(f"{name} {i}.wav", wavs[0], sr)
        parts.append(f"{name} {i}.wav")
    mp3(parts, f"qwen-test/copie {name}.mp3")
    note(f"copie {name}: {sum(sf.info(p).duration for p in parts):.1f} s d'audio en {time.time()-t:.0f} s")
