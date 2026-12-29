"""Essai : copier la voix des anciennes vidéos du propriétaire (demandé le 30/12). Ne publie rien."""
import subprocess, numpy as np, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
REF = ("Il manque plus de deux cents kilos d'uranium, de quoi fabriquer plusieurs bombes atomiques. "
       "Tout commence à Pierrelatte, l'usine qui enrichit l'uranium de la bombe française.")
TEXTS = ["En deux mille vingt-deux, un pays entier a disparu d'internet. Et il a suffi d'une seule chose : un câble, cassé au fond de l'océan.",
         "On croit souvent qu'internet passe par les satellites. En réalité, entre les continents, presque toutes les données passent au fond des mers."]
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voix/ref_ancienne.mp3','ref.wav'], check=True)
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
prompt = model.create_voice_clone_prompt(ref_audio="ref.wav", ref_text=REF)
for take in (1, 2):
    out = []
    for text in TEXTS:
        torch.manual_seed(take)
        w, sr = model.generate_voice_clone(text=text, language="French", voice_clone_prompt=prompt)
        out += [np.asarray(w[0], np.float32), np.zeros(int(.45*sr), np.float32)]
    sf.write('a.wav', np.concatenate(out), sr)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','a.wav','-af','loudnorm=I=-16:TP=-1.5','-ar','44100',f'res/voix{take}.mp3'], check=True)
