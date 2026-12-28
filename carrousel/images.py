# Une peinture 9:16 (SDXL 1.0 + SDXL-Lightning, 8 pas, processeur). Usage : images.py <post> <index>
# Chaque image d'un carrousel a son propre texte de description et sa propre graine : aucune n'est réutilisée.
import gc, hashlib, json, os, sys, torch
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
STYLE = ("oil painting, muted desaturated colors, soft overcast light, cinematic composition, "
         "painterly brush strokes, atmospheric, highly detailed, ")

def prompts(p):
    return [p["cover_prompt"]] + [s[k] for s in p["subjects"] for k in ("label_prompt", "text_prompt")]

post, i = sys.argv[1], int(sys.argv[2])
p = json.load(open(f"carrousel/posts/{post}.json", encoding="utf-8"))
prompt = prompts(p)[i]
seed = int(hashlib.sha1(f"{post}|{i}|{prompt}".encode()).hexdigest()[:8], 16)
args = dict(torch_dtype=torch.float32, variant="fp16", use_safetensors=True)
text = StableDiffusionXLPipeline.from_pretrained(BASE, unet=None, vae=None, **args)
pe, _, pooled, _ = text.encode_prompt(STYLE + prompt, do_classifier_free_guidance=False)
del text; gc.collect()
pipe = StableDiffusionXLPipeline.from_pretrained(BASE, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, **args)
pipe.load_lora_weights("ByteDance/SDXL-Lightning", weight_name="sdxl_lightning_8step_lora.safetensors")
pipe.fuse_lora()
pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
pipe.vae.enable_tiling()
img = pipe(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=768, height=1344, num_inference_steps=8,
           guidance_scale=0, generator=torch.Generator().manual_seed(seed)).images[0]
os.makedirs("img", exist_ok=True)
img.save(f"img/{post}__{i}.jpg", quality=92)
