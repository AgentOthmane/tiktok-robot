# Copie de voix : les deux extraits "pose" servent de référence au modèle Base,
# qui lit ensuite de nouvelles phrases. On juge si la voix reste la même.
import time, subprocess, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

REF_TEXT = ("Tu vis à Pompéi, le jour où le Vésuve va exploser. Il te reste moins de vingt-quatre heures. "
            "Nous sommes en l'an soixante-dix-neuf, près de la baie de Naples.")
PHRASES = [
    "Ce matin, tu entres chez le boulanger. Le pain sort du four, la rue est pleine, personne ne s'inquiète.",
    "Vers treize heures, la montagne explose. Une colonne de cendres monte à plus de trente kilomètres.",
    "Aujourd'hui encore, des millions de personnes vivent au pied du volcan.",
]
t = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
log = [f"chargement {time.time()-t:.0f} s"]
for name in ("pose 1", "pose 2"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"qwen-test/qwen {name}.mp3", "-ac", "1", f"ref {name}.wav"], check=True)
    prompt = model.create_voice_clone_prompt(ref_audio=f"ref {name}.wav", ref_text=REF_TEXT)
    parts, t = [], time.time()
    for i, phrase in enumerate(PHRASES):
        torch.manual_seed(1)
        wavs, sr = model.generate_voice_clone(text=phrase, language="French", voice_clone_prompt=prompt)
        sf.write(f"{name} {i}.wav", wavs[0], sr)
        parts.append(f"{name} {i}.wav")
    dur = sum(sf.info(p).duration for p in parts)
    args = sum((["-i", p] for p in parts), [])
    pads = "".join(f"[{i}:a]apad=pad_dur=0.35[a{i}];" for i in range(len(parts)))
    graph = pads + "".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-1.5"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", graph,
                    "-ar", "44100", "-b:a", "160k", f"qwen-test/copie {name}.mp3"], check=True)
    log.append(f"copie {name}: {dur:.1f} s d'audio en {time.time()-t:.0f} s")
    print(log[-1], flush=True)
    open("qwen-test/resultat.txt", "w").write("\n".join(log) + "\n")
