# Voix Qwen (référence « aigue 1 » validée) pour la vidéo d'essai : un fichier par phrase.
import json, os, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
REF_TEXT = ("Tu vis à Pompéi, le jour où le Vésuve va exploser. Il te reste moins de vingt-quatre heures. "
            "Nous sommes en l'an soixante-dix-neuf, près de la baie de Naples.")
os.system("ffmpeg -y -loglevel error -i essai/ref.mp3 ref.wav")
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
p = m.create_voice_clone_prompt(ref_audio="ref.wav", ref_text=REF_TEXT)
os.makedirs("voix", exist_ok=True)
for i, t in enumerate(json.load(open("essai/essai.json"))["phrases"]):
    torch.manual_seed(1)
    w, sr = m.generate_voice_clone(text=t, language="French", voice_clone_prompt=p)
    sf.write(f"voix/{i:02d}.flac", w[0], sr)
    print(i, len(w[0]) / sr, flush=True)
