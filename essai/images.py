# Peintures de la vidéo d'essai (même recette que les carrousels). Usage : images.py <index>
import gc, json, sys, os, torch
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler
BASE = "stabilityai/stable-diffusion-xl-base-1.0"
STYLE = ("oil painting, rich cinematic light, warm and cool contrast, bright clear subject, "
         "painterly brush strokes, highly detailed, ")
i = int(sys.argv[1]); prompt = json.load(open("essai/essai.json"))["images"][i]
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
           guidance_scale=0, generator=torch.Generator().manual_seed(2900 + i)).images[0]
os.makedirs("img", exist_ok=True); img.save(f"img/{i:02d}.jpg", quality=93)
